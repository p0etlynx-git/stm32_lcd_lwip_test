Отлично! Вот **обновлённая финальная версия README.md** с учётом вашего уточнения про `sys_arch.c`. Теперь она полностью соответствует реальному опыту и не содержит ложных шагов.

Вы можете скопировать её в свой репозиторий как есть.

---

```markdown
# STM32F767ZI Template: LwIP + LCD (I2C/DMA) + PlatformIO

Этот проект — готовый **шаблон** для разработки на базе STM32F767ZI (Nucleo-144) с использованием:
- **LwIP** (Ethernet) — библиотека из реестра PlatformIO
- **LCD 20x4 через I2C (PCF8574)** с DMA-поддержкой
- **UART-отладка** (USART3) с DMA
- **Настройка IntelliSense** через clangd (без конфликтов с Microsoft C/C++)

Проект собран на основе опыта переноса конфигурации из STM32CubeMX в PlatformIO с сохранением структуры и функциональности.

---

## 🚀 Быстрый старт (если у вас уже есть этот репозиторий)

1. **Клонируйте репозиторий** и откройте его в VSCode.
2. **Установите расширения** (см. раздел «Требования»).
3. **Сгенерируйте базу для IntelliSense**:
   ```bash
   pio run -t compiledb
   ```
4. **Соберите проект**:
   ```bash
   pio run
   ```
5. **Прошейте плату**:
   ```bash
   pio run --target upload
   ```
6. **Откройте монитор порта** (UART3, 115200) для отладки:
   ```bash
   pio device monitor
   ```

---

## 📋 Требования

- **VSCode** с установленными расширениями:
  - [PlatformIO IDE](https://marketplace.visualstudio.com/items?itemName=platformio.platformio-ide)
  - [clangd](https://marketplace.visualstudio.com/items?itemName=llvm-vs-code-extensions.vscode-clangd)
  - [Cortex-Debug](https://marketplace.visualstudio.com/items?itemName=marus25.cortex-debug) (для отладки)
- **STM32CubeMX** (для генерации конфигурации)
- **Git** (для клонирования, опционально)
- **Плата**: STM32F767ZI (Nucleo-144)
- **PHY**: LAN8742A (встроен в плату)

---

## 🧭 Пошаговая инструкция создания проекта с нуля

### 1. Настройка периферии в STM32CubeMX

1. Создайте новый проект для **STM32F767ZI**.
2. Настройте тактирование: **HSE = 8 МГц** (внешний кварц), **PLL → 216 МГц**.
3. Включите периферию:
   - **ETH** (RMII, PHY Address = 0x00, LAN8742A)
   - **USART3** (Asynchronous, 115200 бод)
   - **I2C1** (Standard mode, 100 кГц) — для LCD
   - **DMA** для USART3 и I2C1:
     - I2C1_TX: DMA1 Stream 6, Channel 1, Very High
     - I2C1_RX: DMA1 Stream 5, Channel 1, High
     - USART3_RX: DMA1 Stream 1, Channel 4, Medium
     - USART3_TX: DMA1 Stream 3, Channel 4, Low
4. Включите **LwIP** (Middleware) с настройками по умолчанию (IPV4, без ОС).
5. Сгенерируйте код с **Toolchain = Makefile** (или MDK-ARM — не важно, мы возьмём только файлы).

### 2. Создание проекта в PlatformIO

1. Откройте PlatformIO Home → **New Project**.
2. Название: `stm32_lcd_lwip_template`.
3. Плата: **Nucleo-F767ZI**.
4. Фреймворк: **STM32Cube** (это важно!).
5. Нажмите **Finish**.

### 3. Копирование файлов из CubeMX

**Из папки `Core/Src/` (CubeMX) → скопируйте в `src/` вашего PlatformIO проекта:**
- `gpio.c`, `usart.c`, `i2c.c`, `dma.c`
- `stm32f7xx_it.c`, `stm32f7xx_hal_msp.c`
- `lwip.c` (если есть в `LWIP/App`)
- `ethernetif.c` (если есть в `LWIP/Target`)
- (опционально) `main.c` (но вы можете написать свой)

**Из папки `Core/Inc/` → скопируйте в `include/`:**
- `main.h`, `gpio.h`, `usart.h`, `i2c.h`, `dma.h`
- `stm32f7xx_it.h`, `stm32f7xx_hal_msp.h`
- `stm32f7xx_hal_conf.h` (настройте включённые модули)

**Из папки `LWIP/App` → скопируйте `lwip.h` в `include/`, `lwip.c` в `src/` (если не скопировали ранее).**

**Из папки `LWIP/Target` → скопируйте в `include/`:**
- `lwipopts.h`
- `ethernetif.h`

В `src/` скопируйте `ethernetif.c`.

**Важно:** `sys_arch.c` **не нужно создавать или копировать** — он автоматически подгружается из библиотеки `STM32Cube Middleware-LwIP`. Библиотека предоставляет готовую реализацию системных функций для STM32 (без ОС), включая `sys_now()`, `sys_arch_protect()` и заглушки для семафоров.

### 4. Настройка `platformio.ini`

Приведённый ниже файл уже настроен под ваш проект. Скопируйте его в корень:

```ini
[platformio]
src_dir = .

[env:nucleo_f767zi]
platform = ststm32
board = nucleo_f767zi
framework = stm32cube
board_build.stm32cube.custom_config_header = yes
build_type = debug

; Путь к вашему файлу конфигурации HAL
board_build.stm32cube.conf_header = include/stm32f7xx_hal_conf.h

; Исходники: только ваши файлы из src/ (LwIP подтянется из библиотеки)
build_src_filter = 
    +<src/*.c>

; Флаги компиляции
build_flags =
    -DUSE_HAL_DRIVER
    -DSTM32F767xx
    -I./include
    -I./lib/lcd_i2c_dma

; Отладка
debug_tool = stlink
debug_init_break = tbreak main
debug_svd_path = ./STM32F7x7.svd   ; скачайте SVD-файл

; Монитор UART
monitor_speed = 115200

; Библиотеки (LwIP из реестра, LCD локально)
lib_deps =
    mincrmatt12/STM32Cube Middleware-LwIP@~2.1.2

; Указываем путь к lwipopts.h (ваш файл в include/)
custom_lwip_opts_location = ./include/lwipopts.h
```

### 5. Подключение LCD-драйвера

**Локально (рекомендуется для шаблона):**
1. Скопируйте папку `lcd_i2c_dma` (с `.h` и `.c`) в папку `lib/` вашего проекта.
2. В `platformio.ini` добавьте `-I./lib/lcd_i2c_dma` в `build_flags` (уже есть).

**Если хотите подключать с GitHub:**
- Удалите локальную папку `lib/lcd_i2c_dma`.
- В `platformio.ini` замените `lib_deps` на:
  ```ini
  lib_deps =
      mincrmatt12/STM32Cube Middleware-LwIP@~2.1.2
      https://github.com/p0etlynx-git/stm32f767zi_lcd_dma.git
  ```
- Убедитесь, что в репозитории LCD есть корректный `library.json`.

### 6. Проверка сборки

```bash
pio run
```

Если ошибок нет — проект собран. Если есть ошибки `undefined reference` — проверьте, что все файлы из CubeMX скопированы.

---

## 🧠 Настройка IntelliSense (clangd)

### Почему clangd?

Расширение Microsoft C/C++ конфликтует с clangd, но PlatformIO требует его для работы. Поэтому мы отключаем IntelliSense Microsoft и используем clangd.

### Шаги:

1. **Установите расширение clangd** (llvm-vs-code-extensions.vscode-clangd).
2. **Сгенерируйте базу компиляции**:
   ```bash
   pio run -t compiledb
   ```
   Файл `compile_commands.json` появится в корне проекта.
3. **Создайте файл `.clangd`** в корне проекта:
   ```yaml
   CompileFlags:
     CompilationDatabase: .
     Add:
       - -I./include
       - -I./lib/lcd_i2c_dma
     Remove:
       - -W*
       - -m*
   ```
4. **Настройте `.vscode/settings.json`** для отключения IntelliSense Microsoft:
   ```json
   {
       "C_Cpp.intelliSenseEngine": "disabled",
       "C_Cpp.errorSquiggles": "disabled",
       "C_Cpp.autocomplete": "disabled",
       "clangd.arguments": [
           "--compile-commands-dir=${workspaceFolder}",
           "--background-index",
           "--clang-tidy"
       ]
   }
   ```
5. **Перезапустите VSCode** или выполните `Ctrl+Shift+P` → `clangd: Restart language server`.

**Примечание:** При старте VSCode может появляться сообщение о конфликте расширений — это нормально, через несколько секунд clangd перехватывает управление, и ошибки исчезают.

---

## 📂 Структура проекта

```
stm32_lcd_lwip_template/
├── .vscode/
│   └── settings.json          # настройки VSCode (отключение IntelliSense)
├── .clangd                    # настройки clangd (база компиляции + пути)
├── .gitignore                 # исключает .pio/, compile_commands.json и др.
├── platformio.ini             # главный файл конфигурации
├── README.md                  # этот документ
├── include/
│   ├── main.h
│   ├── gpio.h
│   ├── usart.h
│   ├── i2c.h
│   ├── dma.h
│   ├── stm32f7xx_it.h
│   ├── stm32f7xx_hal_msp.h
│   ├── stm32f7xx_hal_conf.h   # конфигурация HAL
│   ├── lwipopts.h             # настройки LwIP
│   ├── lwip.h
│   ├── ethernetif.h
│   └── sys_arch.h             # (может быть, но необязательно, т.к. библиотека предоставляет свой)
├── src/
│   ├── main.c
│   ├── gpio.c
│   ├── usart.c
│   ├── i2c.c
│   ├── dma.c
│   ├── stm32f7xx_it.c
│   ├── stm32f7xx_hal_msp.c
│   ├── lwip.c
│   ├── ethernetif.c
│   └── system_stm32f7xx.c     (из CubeMX)
└── lib/
    └── lcd_i2c_dma/           # локальный драйвер LCD
        ├── lcd_i2c_dma.h
        └── lcd_i2c_dma.c
```

---

## ⚠️ Возможные проблемы и их решения

| Проблема | Решение |
| :--- | :--- |
| **`lwipopts.h not found`** | Убедитесь, что файл лежит в `include/` и в `platformio.ini` указан `custom_lwip_opts_location = ./include/lwipopts.h`. |
| **Конфликт расширений при старте VSCode** | Игнорируйте — после загрузки clangd работает стабильно. |
| **Ошибка `undefined reference to sys_now`** | Убедитесь, что библиотека `STM32Cube Middleware-LwIP` подключена через `lib_deps`. Она предоставляет `sys_arch.c`. |
| **Не видит `stm32f7xx_hal_conf.h` в системных файлах** | Добавьте в `.clangd` fallback-пути `-I./include` (уже есть в примере). |
| **Не подключается библиотека LCD с GitHub** | Используйте локальную папку `lib/lcd_i2c_dma` или исправьте `library.json` в репозитории драйвера. |

---

## 🛠️ Полезные команды

| Команда | Описание |
| :--- | :--- |
| `pio run` | Собрать проект |
| `pio run --target upload` | Прошить плату |
| `pio device monitor` | Открыть UART-терминал (115200 бод) |
| `pio run -t compiledb` | Сгенерировать `compile_commands.json` для clangd |
| `pio run --target clean` | Очистить временные файлы |

---

## 📌 Дальнейшие шаги

После того как вы освоите этот шаблон, вы можете:

1. **Настроить статический IP** в `lwipopts.h` (или оставить DHCP).
2. **Написать TCP-эхо-сервер** на основе LwIP.
3. **Добавить JSON-парсер** (например, `cJSON` через `lib_deps`).
4. **Интегрировать ESP32-C3** для Wi-Fi связи (UDP-клиент).
5. **Добавить хранение данных во Flash** (использовать `STM32 HAL Flash`).

---

## 👤 Автор

**Lynx (Спринджюнас Андрюс)**  
Этот проект создан в процессе обучения и отладки работы с LwIP и LCD на STM32F767ZI.

---

## 📄 Лицензия

Проект распространяется как есть. Можете использовать как основу для своих проектов.
```
