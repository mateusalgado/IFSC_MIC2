"""Build Labirinto nine-stage campaign or its optional hardware diagnostic; Python 3 + GNU Arm Embedded required."""
import argparse
from pathlib import Path
import shutil
import subprocess

root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--cc', default='arm-none-eabi-gcc')
parser.add_argument('--diagnostic', action='store_true')
parser.add_argument('--audio', action='store_true', help='Enable PA8/TIM1 PWM; requires validated buzzer driver circuit')
parser.add_argument('--project', type=Path, help='Alternate project copy for regeneration checks')
parser.add_argument('--output', type=Path, help='Separate output directory for the alternate build')
args = parser.parse_args()
if args.audio and args.diagnostic:
    parser.error('--audio is for the campaign; the diagnostic remains silent.')
compiler = shutil.which(args.cc)
if compiler is None:
    parser.error('Compiler not found. Pass --cc with its executable path.')
base = args.project.resolve() if args.project else root / 'Game_Start2_STM32F411CE'
kernel = base / 'Middlewares/Third_Party/FreeRTOS/Source'
output = args.output.resolve() if args.output else root / 'build' / ('diagnostico' if args.diagnostic else 'campanha-audio' if args.audio else 'campanha')
output.mkdir(parents=True, exist_ok=True)
folders = [base/'Core/Src', base/'Drivers/STM32F4xx_HAL_Driver/Src',
           kernel, kernel/'CMSIS_RTOS_V2']
sources = [p for folder in folders for p in sorted(folder.glob('*.c'))]
sources += [kernel/'portable/GCC/ARM_CM4F/port.c', kernel/'portable/MemMang/heap_4.c']
sources += sorted((base/'Core/Startup').glob('*.s'))
include = [base/'Core/Inc', base/'Drivers/STM32F4xx_HAL_Driver/Inc',
           base/'Drivers/STM32F4xx_HAL_Driver/Inc/Legacy',
           base/'Drivers/CMSIS/Device/ST/STM32F4xx/Include', base/'Drivers/CMSIS/Include',
           kernel/'include', kernel/'CMSIS_RTOS_V2', kernel/'portable/GCC/ARM_CM4F']
target = ['-mcpu=cortex-m4', '-mthumb', '-mfpu=fpv4-sp-d16', '-mfloat-abi=hard']
options = target + ['-std=gnu11', '-O0', '-g3', '-Wall', '-DDEBUG', '-DUSE_HAL_DRIVER',
                    '-DSTM32F411xE', '-ffunction-sections', '-fdata-sections', '--specs=nano.specs']
options += [f'-DAPP_DIAGNOSTIC={int(args.diagnostic)}']
# Keep each named artifact independent of the CubeIDE default in the header.
options += [f'-DAPP_AUDIO_ENABLED={int(args.audio)}']
options += [f'-I{path}' for path in include]
objects = []
for number, source in enumerate(sources):
    obj = output / f'{number:03d}_{source.stem}.o'
    subprocess.run([compiler, *options, '-c', str(source), '-o', str(obj)], check=True)
    objects.append(str(obj))
elf = output / ('diagnostico-spi1.elf' if args.diagnostic else 'labirinto-campanha.elf')
subprocess.run([compiler, *target, *objects, f'-T{base / "STM32F411CEUX_FLASH.ld"}',
                '--specs=nano.specs', '--specs=nosys.specs', '-Wl,--gc-sections',
                f'-Wl,-Map={output / "firmware.map"}', '-Wl,--start-group', '-lc', '-lm',
                '-Wl,--end-group', '-o', str(elf)], check=True)
subprocess.run([compiler.replace('gcc', 'size'), str(elf)], check=True)
print(f'Linked {len(objects)} objects: {elf}')
for suffix, fmt in [('hex', 'ihex'), ('bin', 'binary')]:
    target_file = elf.with_suffix('.' + suffix)
    subprocess.run([compiler.replace('gcc', 'objcopy'), '-O', fmt, str(elf), str(target_file)], check=True)
    print(f'Generated {target_file}')
print('Build complete. Hardware execution must be checked on the board.')
