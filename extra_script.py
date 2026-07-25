import os
Import("env")

# Включаем пути инструментария (опционально)
env.Replace(COMPILATIONDB_INCLUDE_TOOLCHAIN=True)

# Указываем путь к файлу базы в корень проекта
env.Replace(COMPILATIONDB_PATH=os.path.join("$PROJECT_DIR", "compile_commands.json"))

# Принудительно добавляем все флаги из build_flags в базу
# (по умолчанию PlatformIO это делает, но на всякий случай)