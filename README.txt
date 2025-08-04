Инструкция : https://telegra.ph/Parser-username-iz-chatov-v-telegram-08-04

Если хотите запуск без консоли, использовать скрипт как .exe нужно сделать следующие:

1. Окрыть cmd
2. Ввести команду : cd (путь до файла parser.py) | Пример - cd C:\1\tg_parser\dist\tg_parser_v1
3. Ввести команду : pyinstaller --onefile --noconsole parser.py
4. Дождаться создание .exe файла
5. перейти в папку \dist и перенести туда файл config.json