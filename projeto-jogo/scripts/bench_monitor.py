"""Read-only SWD bench log. Requires the exact ELF/BIN flashed on the board.

Hot-plug snapshots do not halt/reset the MCU; a RAM snapshot is not atomic.
This measures sampled runtime health, not electrical integrity or gameplay.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time

BASE = 0x20000000
SIZE = 0x8000
GAME_FIELDS = ['state', 'reason', 'scene', 'state_ms', 'remaining_ms', 'score',
               'collisions', 'timeouts', 'x_milli', 'y_milli', 'lives', 'map_index',
               'title_choice', 'tutorial_step']
METRICS = ['first_fault', 'transport_error', 'uwTick', 'xTickCount', 'xSchedulerRunning',
           'game_input_stack_free', 'game_logic_stack_free', 'game_render_stack_free',
           'game_late_ticks', 'game_min_free_heap', 'game_perf_clock_hz',
           'game_input_max_cycles', 'game_logic_max_cycles', 'game_render_max_cycles',
           'game_adc_irq_max_cycles']

def run(command, timeout=45):
    result = subprocess.run(command, capture_output=True, text=True,
                            errors='replace', timeout=timeout)
    if result.returncode:
        raise RuntimeError(result.stdout + result.stderr)
    return result.stdout

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cli', required=True, type=Path)
    p.add_argument('--toolchain', required=True, type=Path)
    p.add_argument('--elf', required=True, type=Path)
    p.add_argument('--serial', required=True)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--duration', type=float, default=1800)
    p.add_argument('--interval', type=float, default=10)
    p.add_argument('--frequency', default='1000')
    a = p.parse_args()
    if a.duration < 0 or a.interval <= 0:
        p.error('duration must be >= 0 and interval must be > 0')
    a.output.mkdir(parents=True, exist_ok=True)
    logpath = a.output/'samples.jsonl'
    if logpath.exists():
        p.error('Use a new output directory; existing evidence is not overwritten.')
    suffix = '.exe' if (a.toolchain/'arm-none-eabi-nm.exe').exists() else ''
    symbols = {}
    for line in run([str(a.toolchain/('arm-none-eabi-nm'+suffix)), '-S', str(a.elf)]).splitlines():
        m = re.fullmatch(r'([0-9a-fA-F]+) ([0-9a-fA-F]+) \w (\S+)', line)
        if m: symbols[m[3]] = (int(m[1], 16), int(m[2], 16))
    for name in METRICS + ['adc_queue', 'input_queue', 'frame_queue', 'rendered_scene_queue']:
        if name not in symbols: p.error('Missing ELF symbol: '+name)
    command = [str(a.toolchain/('arm-none-eabi-gdb'+suffix)), '-batch', str(a.elf)]
    specs = [('Game', f) for f in GAME_FIELDS]
    specs += [('JoystickSample', f) for f in ['x', 'y', 'valid', 'calibrated', 'timestamp']]
    specs += [('AdcSample', f) for f in ['x', 'y', 'timestamp']]
    specs += [('Queue_t', f) for f in ['pcHead', 'uxMessagesWaiting']]
    for typ, field in specs:
        command += ['-ex', 'printf "LAYOUT '+typ+'.'+field+' %u %u\\n", '
                    '(unsigned)&(('+typ+'*)0)->'+field+', '
                    '(unsigned)sizeof((('+typ+'*)0)->'+field+')']
    layout_text = run(command)
    layout = {key: (int(off), int(size)) for key, off, size in
              re.findall(r'LAYOUT (\w+\.\w+) (\d+) (\d+)', layout_text)}
    if len(layout) != len(specs): raise RuntimeError('Cannot decode ELF type layouts: '+layout_text)
    connection = [str(a.cli), '-c', 'port=SWD', 'sn='+a.serial,
                  'mode=HOTPLUG', 'freq='+a.frequency]
    binary = a.elf.with_suffix('.bin').read_bytes()
    uploaded = a.output/'flash-check.bin'
    text = run(connection + ['-u', '0x08000000', str(len(binary)), str(uploaded.resolve())])
    (a.output/'flash-check.log').write_text(text, encoding='utf-8')
    # HEX omits alignment gaps, while objcopy BIN fills them with zero. Erased
    # Flash contains FF in those gaps; compare only explicitly programmed bytes.
    flash = uploaded.read_bytes()
    if len(flash) != len(binary): raise RuntimeError('Incomplete Flash read')
    upper = 0
    checked = 0
    for line in a.elf.with_suffix('.hex').read_text().splitlines():
        record = bytes.fromhex(line.removeprefix(':'))
        if sum(record) & 255: raise RuntimeError('Invalid HEX checksum')
        count, kind = record[0], record[3]
        address = int.from_bytes(record[1:3], 'big')
        payload = record[4:4+count]
        if kind == 4: upper = int.from_bytes(payload, 'big') << 16
        elif kind == 2: upper = int.from_bytes(payload, 'big') << 4
        elif kind == 0:
            offset = upper+address-0x08000000
            if offset < 0 or flash[offset:offset+count] != payload or binary[offset:offset+count] != payload:
                raise RuntimeError('ELF/BIN/HEX does not match the board Flash.')
            checked += count
    if not checked: raise RuntimeError('Empty HEX image')
    metadata = {'elf': str(a.elf.resolve()), 'bin_sha256': hashlib.sha256(binary).hexdigest(),
                'duration_s': a.duration, 'interval_s': a.interval,
                'serial': a.serial, 'started_utc': datetime.now(timezone.utc).isoformat(),
                'symbols': symbols, 'layout': layout, 'mode': 'HOTPLUG, no halt/reset'}
    (a.output/'metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    start = time.monotonic()
    previous_tick = None
    previous_state = None
    last_notice = -60.0
    failures = 0
    summary = {'completed': False, 'samples': 0, 'read_errors': 0, 'reset_detected': False,
               'fault_detected': False, 'stalled_tick': False}
    with logpath.open('x', encoding='utf-8') as log:
        while True:
            sample_start = time.monotonic()
            elapsed = sample_start - start
            try:
                ramfile = a.output/'latest-ram.bin'
                text = run(connection + ['-score', '-u', hex(BASE), str(SIZE),
                                          str(ramfile.resolve()), '-r32', '0x40020810', '4'])
                (a.output/'latest-read.log').write_text(text, encoding='utf-8')
                if 'Core is running' not in text: raise RuntimeError('MCU is not running: '+text)
                data = ramfile.read_bytes()
                if len(data) != SIZE: raise RuntimeError('Incomplete RAM snapshot')
                def value(addr, size, signed=False):
                    off = addr-BASE
                    if off < 0 or off+size > len(data): raise RuntimeError('Pointer outside snapshot')
                    return int.from_bytes(data[off:off+size], 'little', signed=signed)
                def symbol(name): return value(*symbols[name])
                def field(addr, typ, name):
                    off, size = layout[typ+'.'+name]
                    return value(addr+off, size, name in ['x_milli','y_milli'] or
                                 (typ == 'JoystickSample' and name in ['x','y']))
                def queue(name):
                    q = symbol(name)
                    if field(q, 'Queue_t', 'uxMessagesWaiting') == 0:
                        raise RuntimeError('Queue not yet populated: '+name)
                    return field(q, 'Queue_t', 'pcHead')
                adc, inp, frame = queue('adc_queue'), queue('input_queue'), queue('frame_queue')
                sample = {name: symbol(name) for name in METRICS}
                sample.update({'elapsed_s': round(elapsed, 3),
                               'utc': datetime.now(timezone.utc).isoformat(),
                               'game': {f: field(frame, 'Game', f) for f in GAME_FIELDS},
                               'adc': {f: field(adc, 'AdcSample', f) for f in ['x','y','timestamp']},
                               'input': {f: field(inp, 'JoystickSample', f)
                                         for f in ['x','y','valid','calibrated','timestamp']},
                               'rendered_scene': value(queue('rendered_scene_queue'),4)})
                gpio = re.search(r'0x40020810\s*:\s*([0-9A-Fa-f]+)', text, re.I)
                sample['button_pressed'] = not bool(int(gpio[1],16)&0x8000) if gpio else None
                tick = sample['uwTick']
                if previous_tick is not None:
                    if tick < previous_tick: summary['reset_detected'] = True
                    if tick == previous_tick: summary['stalled_tick'] = True
                if sample['first_fault'] or sample['transport_error'] or sample['game']['state'] == 9:
                    summary['fault_detected'] = True
                previous_tick = tick
                log.write(json.dumps(sample)+'\n'); log.flush()
                summary['samples'] += 1
                failures = 0
                state = (sample['game']['state'], sample['game']['map_index'], sample['game']['tutorial_step'])
                if elapsed-last_notice >= 60 or state != previous_state:
                    print(json.dumps(sample), flush=True)
                    last_notice = elapsed
                previous_state = state
                if summary['reset_detected'] or summary['fault_detected'] or summary['stalled_tick']:
                    print('UNHEALTHY: '+json.dumps(summary), flush=True)
                    break
                if elapsed >= a.duration:
                    summary['completed'] = True
                    break
            except (RuntimeError, subprocess.TimeoutExpired) as exc:
                summary['read_errors'] += 1
                failures += 1
                log.write(json.dumps({'elapsed_s': round(elapsed,3), 'error': str(exc)})+'\n'); log.flush()
                print('READ_ERROR: '+str(exc), flush=True)
                if failures >= 3: break
            delay = max(0, a.interval-(time.monotonic()-sample_start))
            time.sleep(delay)
    summary['elapsed_s'] = round(time.monotonic()-start, 3)
    summary['ended_utc'] = datetime.now(timezone.utc).isoformat()
    (a.output/'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('SUMMARY: '+json.dumps(summary), flush=True)
    return 0 if summary['completed'] else 1

if __name__ == '__main__':
    raise SystemExit(main())
