"""
Главный файл запуска — генерирует все изображения проекта
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from meme_generator import generate_base_meme, generate_deep_fried_meme, generate_demotivator, generate_emoji_meme
from texture_generator import (generate_chessboard, generate_gradient, generate_grid,
                                generate_starfield, generate_cyberpunk_grid, generate_dungeon_map)
from avatar_generator import (generate_basic_avatar, generate_cyberpunk_avatar,
                               generate_pixel_avatar, generate_rpg_guild_icon, generate_magic_sigil)
from color_filters import run_all_filters

if __name__ == "__main__":
    print("=" * 50)
    print("  PIL IMAGE GENERATOR — Генерация всех изображений")
    print("=" * 50)

    print("\n[ЧАСТЬ 1] Мемы")
    generate_base_meme()
    generate_deep_fried_meme()
    generate_demotivator()
    generate_emoji_meme()

    print("\n[ЧАСТЬ 1] Текстуры")
    generate_chessboard()
    generate_gradient()
    generate_grid()
    generate_starfield()
    generate_cyberpunk_grid()
    generate_dungeon_map()

    print("\n[ЧАСТЬ 2] Аватары")
    generate_basic_avatar("АБ", shape="circle")
    generate_basic_avatar("ИВ", shape="hexagon")
    generate_cyberpunk_avatar("CY")
    generate_pixel_avatar("PX")
    generate_rpg_guild_icon("D")
    generate_magic_sigil()

    print("\n[ЧАСТЬ 2] Фильтры")
    run_all_filters()

    print("\n" + "=" * 50)
    print("  ВСЕ ИЗОБРАЖЕНИЯ СГЕНЕРИРОВАНЫ!")
    print("  Смотрите папки: output/memes, textures, avatars, filters")
    print("=" * 50)
