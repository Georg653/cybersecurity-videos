# Lava Story · русская озвучка для всех форматов

[Форматы](README.md) · [Скрипт](voice.py) · [Пример на шесть дублей](spy/story.txt)

Lava Story — название нашей настройки. Речь создаёт локальный [qwentts.cpp](https://github.com/ServeurpersoCom/qwentts.cpp) с Qwen3-TTS Base 1.7B по короткой записи и её расшифровке. FFmpeg и NumPy собирают финальную дорожку. После установки интернет, платный API и видеокарта не нужны. Если автор уже записал выпуск, используй его запись и пропусти синтез.

## 1. Сохрани голос отдельно

Для восстановления именно этого голоса понадобится личный архив Lava-Story-private.zip. Сохрани его в приватной резервной копии вместе с двумя файлами модели. В Git их нет. Распакуй из корня репозитория в PowerShell, указав свой путь к архиву.

~~~powershell
Expand-Archive 'D:\Backup\Lava-Story-private.zip' local/Lava-Story
Get-ChildItem local/Lava-Story
~~~

- local/Lava-Story/story.wav — чистый голос без музыки и шумов. Наш образец длится 13,2 с, моно, 24 кГц.
- local/Lava-Story/story.txt — точные слова из **образца** в UTF-8. Рядом с WAV, без ремарок.
- formats/spy/story.txt — **новый текст для чтения**, не расшифровка образца. Для своего выпуска создай local/script.txt.

Без архива можно записать свой образец или использовать голос с разрешения владельца. Тембр изменится. Выбери связный разговорный фрагмент с вопросом и естественной сменой интонации. Для перевода записи в нужный формат используй следующую команду после установки FFmpeg.

~~~powershell
New-Item -ItemType Directory -Force local/Lava-Story
ffmpeg -n -i local/reference.wav -ar 24000 -ac 1 -c:a pcm_s16le local/Lava-Story/story.wav
~~~

## 2. Установка на Windows x64

Подготовь Git, Python 3.11 или 3.12, CMake, Ninja, GCC и G++ из WinLibs MinGW-w64 UCRT POSIX, FFmpeg с фильтрами atempo, acompressor и alimiter. Добавь их в PATH. Папку mingw64\bin оставь в PATH и при запуске, там библиотеки времени выполнения. Модели занимают примерно 2,44 ГБ, оставь дополнительное место под сборку и дубли. Режим CPU с OpenMP. Собирай на машине, где будет работать голос, поскольку GGML_NATIVE учитывает процессор.

Команды выполняй из корня проекта в PowerShell. Для первой установки выбери свободную папку C:\TTS. Если движок уже есть, переходи к проверке и передавай его путь через --engine.

~~~powershell
Get-Command git,python,cmake,ninja,gcc,g++,ffmpeg,curl.exe
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install numpy
$E = 'C:\TTS'
git clone https://github.com/ServeurpersoCom/qwentts.cpp.git $E
git -C $E checkout f7e9ad57e01b2fb6a3f55785d683e09a19cc0153
git -C $E submodule update --init --recursive
cmake -S $E -B "$E/build" -G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DGGML_CUDA=OFF -DGGML_NATIVE=ON -DGGML_OPENMP=ON
cmake --build "$E/build" --target qwen-tts -j 4
& "$E/build/qwen-tts.exe" --help
~~~

Скачай [модель и кодек](https://huggingface.co/Serveurperso/Qwen3-TTS-GGUF/tree/main). Кодек BF16 сохраняется под коротким именем codec.gguf. Сверь SHA-256 до первого запуска.

~~~powershell
$base = 'https://huggingface.co/Serveurperso/Qwen3-TTS-GGUF/resolve/main'
$model = 'qwen-talker-1.7b-base-Q8_0.gguf'
curl.exe -fL "$base/$model" -o "$E/$model"
curl.exe -fL "$base/qwen-tokenizer-12hz-BF16.gguf" -o "$E/codec.gguf"
if ((Get-FileHash "$E/$model").Hash -ne '4b9a33a236908dd9435a42f7a396e38038329d053b704342a6413c08544c4fda') { throw 'Проверь модель' }
if ((Get-FileHash "$E/codec.gguf").Hash -ne 'cc04d7352ff4cb339435cdccf59cf38e6e92f3cf789bc94a6a1b467093bafa18') { throw 'Проверь кодек' }
~~~

## 3. Проверка, проба и выпуск

Разделяй смысловые блоки пустой строкой. Каждый блок синтезируется целиком. Вопросы первого абзаца Spy должны звучать как одна мысль. Старый способ с нарезкой после каждого вопроса здесь давал слишком много завершающих интонаций.

~~~powershell
$py = '.\.venv\Scripts\python.exe'
$text = 'formats/spy/story.txt'
& $py formats/voice.py $text local/probe --check
& $py formats/voice.py $text local/probe --take 1
Start-Process local/probe/flow0.wav
~~~

Проверка ищет файлы и FFmpeg. Пробный дубль проверяет сам движок. Прослушай начало, имена, ударения и конец фразы. После одобрения запусти полный проход в новой папке. Для своей истории поменяй $text.

~~~powershell
& $py formats/voice.py $text local/v1
Start-Process local/v1/mix.wav
ffmpeg -hide_banner -i local/v1/mix.wav -af ebur128=peak=true -f null -
~~~

Результат — flow0.wav и следующие исходные дубли, mix.wav (PCM 16 бит, 48 кГц, моно) и times.json со стартами блоков и концом в секундах. Слова и смены кадров размечай отдельно по финальной дорожке. Для ориентира у Spy V3 длительность 36,167 с, около −18 LUFS и −2,3 dBTP. Это замеры одного выпуска.

## 4. Параметры и правки

| Настройка | Значение Story | Что менять |
|---|---|---|
| --engine и --ref | C:\TTS и local/Lava-Story | Папка движка и папка личной пары story.wav + story.txt |
| Язык и устройство | Russian, CPU | Текст передаётся в stdin в UTF-8 |
| --seed | 167 плюс индекс от нуля | Для шести блоков 167–172. Для варианта поменяй базовое число |
| --temp | 0.78 | Сначала пробуй другой seed. Сравнивай на одном абзаце |
| --max-new | 200 | Если обрезан конец, раздели длинную мысль или увеличь лимит |
| Темп | 1.055, последний блок 1.02 | Меняется в mix() после синтеза. Финалу оставь воздух |
| Добавленные паузы | 170, 120, 120, 130, 200, 340 мс | Для другого числа блоков 130 мс между ними и 340 мс в конце |

Скрипт убирает тишину по краям при пороге 0,005, оставляет 1800 и 2500 отсчётов запаса на 48 кГц, сглаживает края и добавляет 100 мс перед обработкой. Фильтр срезает низ до 65 Гц, atempo меняет скорость, RMS приводится к 0,125. Затем идут выравнивание длины до кадра при 30 fps, компрессор (порог 0,25, отношение 1,6, атака 8 мс, отпускание 110 мс, усиление 1,18) и лимитер 0,86.

**Если звучит механически.** Убери лишние точки, не разбивай перечисление на отдельные записи. Пропиши «ё», числа словами, проверь произношение брендов на слух. Для синтеза можно написать бренд фонетически, в кадре оставь оригинал. Подача разговорная, с любопытством в начале и спокойной развязкой. Не ускоряй запись ради исправления ударения.

**Замена второго дубля.** Номер --take начинается с единицы, поэтому второй блок попадает в flow1.wav. Сохрани одобренные части в новой папке, не меняй порядок абзацев. Сначала прослушай замену, потом собирай.

~~~powershell
New-Item -ItemType Directory local/v2
Get-ChildItem local/v1/flow*.wav | Where-Object Name -ne 'flow1.wav' | Copy-Item -Destination local/v2
& $py formats/voice.py $text local/v2 --take 2 --seed 180
Start-Process local/v2/flow1.wav
& $py formats/voice.py $text local/v2 --mix-only
~~~

Для --mix-only нужны только Python с NumPy, FFmpeg, текст и соответствующие ему дубли. Существующий микс скрипт не перезаписывает. Сохрани рядом с выпуском текст, версию образца, параметры каждого изменения и выбранные WAV. При переносе между машинами одинаковый seed не гарантирует идентичный синтез.

Для сравнения можно вручную попробовать старые настройки Natural (образец smile, seed 125, temp 0.85) или Calm (43, 0.75). Подготовь отдельную папку --ref с нужной парой под именами story.wav и story.txt. Это варианты для прослушивания. Основной голос Spy — Story.
