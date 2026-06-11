# -------------------------
# ПЕРСОНАЖИ
# -------------------------

define k = Character("Артур", color="#4da6ff")
define a = Character("Аня", color="#ff66cc")
define d = Character("Девид", color="#ff4444")
define e = Character("EVA", color="#66ffff")


# -------------------------
# ФОНЫ
# -------------------------

image bg city_night = "images/backgrounds/city_night.png.png"
image bg college_day = "images/backgrounds/college_day.png.png"
image bg classroom = "images/backgrounds/classroom.png.png"
image bg server_room = "images/backgrounds/server_room.png.png"
image bg digital_world = "images/backgrounds/digital_world.png.png"
image bg rooftop_night = "images/backgrounds/rooftop_night.png.png"
image bg core_system = "images/backgrounds/core_system.png.png"
image bg new_world = "images/backgrounds/new_world.png.png"
image bg glitch_world = "images/backgrounds/glitch_world.png.png"


# -------------------------
# СПРАЙТЫ
# -------------------------

image eva blue = "images/sprites/eva_blue.png.png"
image anna normal = "images/sprites/anna_normal.png.png"
image danil smirk = "images/sprites/devid_smirk.png.png"
image kirill normal = "images/sprites/artyr_normal.png.png"


# -------------------------
# СТАРТ
# -------------------------

label start:

    show expression im.Scale("images/backgrounds/city_night.png.png", 1920, 1080)

    show kirill normal at left

    with fade

    k "Опять этот странный сон..."

    k "Город будто зависает на секунду."

    "ERROR 404: REALITY NOT FOUND"

    k "Что это было?.."

    jump morning


# -------------------------
# СЦЕНА 2
# -------------------------

label morning:

    show expression im.Scale("images/backgrounds/college_day.png.png", 1920, 1080)
    with dissolve

    show anna normal at right

    a "Ты опять не спал?"

    k "Мне снился сбой реальности..."

    a "Ты слишком много сидишь за компьютером."

    jump classroom


# -------------------------
# СЦЕНА 3
# -------------------------

label classroom:

    show expression im.Scale("images/backgrounds/classroom.png.png", 1920, 1080)

    show kirill normal at left

    k "Лекция началась как обычно..."

    "Компьютеры резко зависают."

    k "Это уже не нормально..."

    jump server_room_scene


# -------------------------
# СЦЕНА 4
# -------------------------

label server_room_scene:

    show expression im.Scale("images/backgrounds/server_room.png.png", 1920, 1080)

    show kirill normal at left

    k "Я нашёл скрытую папку в системе..."

    k "system/core/reality/"

    show anna normal at right

    a "Не открывай это..."

    menu:

        "Открыть":
            jump open_path

        "Игнорировать":
            jump ignore_path


label open_path:

    k "Я открываю файл..."

    e "Ты не должен был это видеть."

    jump glitch


label ignore_path:

    k "Лучше не трогать..."

    e "Поздно."

    jump glitch


# -------------------------
# СЦЕНА 5
# -------------------------

label glitch:

    show expression im.Scale("images/backgrounds/digital_world.png.png", 1920, 1080)
    with fade

    show eva blue at right

    e "Это симуляция."

    k "Что?!"

    k "Ты кто?!"

    e "Я — система EVA."

    jump danil_scene


# -------------------------
# СЦЕНА 6
# -------------------------

label danil_scene:

    show expression im.Scale("images/backgrounds/college_day.png.png", 1920, 1080)

    show danil smirk at right

    d "Ты тоже заметил баги?"

    k "Ты знаешь об этом?!"

    d "Конечно."

    d "И их можно использовать."

    show anna normal at right

    a "Не слушай его."

    menu:

        "Довериться Данилу":
            jump bad_route

        "Отказаться":
            jump good_route


# -------------------------
# ПЛОХАЯ ВЕТКА
# -------------------------

label bad_route:

    k "Можно использовать систему..."

    d "Вот это правильный выбор."

    jump core


# -------------------------
# ХОРОШАЯ ВЕТКА
# -------------------------

label good_route:

    k "Я не буду этим пользоваться."

    a "Я рада, что ты так решил."

    jump core


# -------------------------
# СЦЕНА 7
# -------------------------

label core:

    show expression im.Scale("images/backgrounds/core_system.png.png", 1920, 1080)

    e "Стабильность падает..."

    k "Что происходит?!"

    e "Мир нестабилен из-за тебя."

    jump rooftop


# -------------------------
# СЦЕНА 8 (ФИНАЛ)
# -------------------------

label rooftop:

    show expression im.Scale("images/backgrounds/rooftop_night.png.png", 1920, 1080)

    k "Если это симуляция... что правда?"

    d "Используй систему!"

    a "Решай сам..."

    menu:

        "Перезапустить мир":
            jump ending_good

        "Ничего не делать":
            jump ending_neutral

        "Уничтожить систему":
            jump ending_bad


# -------------------------
# КОНЦОВКА 1
# -------------------------

label ending_good:

    show expression im.Scale("images/backgrounds/new_world.png.png", 1920, 1080)

    k "Мир перезапущен..."

    e "Новая реальность создана."

    a "Теперь всё спокойно."

    "GOOD END"

    return


# -------------------------
# КОНЦОВКА 2
# -------------------------

label ending_neutral:

    show expression im.Scale("images/backgrounds/city_night.png.png", 1920, 1080)

    k "Я знаю правду..."

    e "Стабильность сохранена."

    "NEUTRAL END"

    return


# -------------------------
# КОНЦОВКА 3
# -------------------------

label ending_bad:

    show expression im.Scale("images/backgrounds/glitch_world.png.png", 1920, 1080)

    k "Я уничтожаю систему!"

    e "Ошибка... ошибка..."

    "SYSTEM FAILURE"

    "BAD END"

    return