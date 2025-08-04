import pygame as __pygame__

from os import name,system
if name == "nt":
    system('cls')
else:
    system('clear')
print('Da windanoe.')

from typing import Any, Callable, get_type_hints, get_args
from types import UnionType
from inspect import signature

__pygame__.init()
__pygame__.font.init()
__pygame__.mixer.init()
FPS = 60
WINDOW_INITALIZED = False


class SurfaceError(Exception):
    def __new__(cls, *args, **kwds):
        return super().__new__(cls, *args, **kwds)


class RotationLoadError(Exception):
    def __new__(cls, *args, **kwds):
        return super().__new__(cls, *args, **kwds)


def enforced_typing(func: Callable[[], Any]):
    """
    Enforces type constraints on the function built. \n
    Functions built must have a return type stated,
    however function's don't need type constraints on parameters, as it assumes that parameter can be of any type.
    """

    def wrapper(*args, **kwargs):
        type_hints = get_type_hints(func)
        sig = signature(func)
        bind = sig.bind(*args, **kwargs)
        bind.apply_defaults()
        map_gen = lambda iterable: tuple(map(lambda x: x.__name__, get_args(iterable)))

        for parameter, value in bind.arguments.items():
            if parameter in type_hints:
                hint: Any = type_hints[parameter]
            else:
                hint = Any

            value_type = type(value)
            if hint != Any:
                if type(hint) == UnionType:
                    if not isinstance(value, get_args(hint)):
                        raise TypeError(
                            f"Expected input type, {map_gen(hint)} "
                            f"for parameter, {parameter}, but got input "
                            f"type, {value_type.__name__}."
                        )
                else:
                    if not isinstance(value, hint):
                        raise TypeError(
                            f"Expected input type, {hint} "
                            f"for parameter, {parameter}, but got input "
                            f"type, {value_type.__name__}."
                        )

        result = func(*args, **kwargs)

        if "return" in type_hints:
            return_hint = type_hints["return"]
        else:
            return_hint = ""
        if return_hint != Any and return_hint != "":
            if type(return_hint) == UnionType:
                if not isinstance(result, get_args(return_hint)):
                    raise TypeError(
                        f"Invalid return from function, {func.__name__}. "
                        f"Expected return type, {map_gen(return_hint)} but got "
                        f"return type, {type(result).__name__}."
                    )
            else:
                if not isinstance(result, return_hint):
                    raise TypeError(
                        f"Invalid return from function, {func.__name__}. "
                        f"Expected return type, {return_hint} but got "
                        f"return type, {type(result).__name__}."
                    )

        return result

    return wrapper


class __source__:
    display = __pygame__.display
    img = __pygame__.image
    font = __pygame__.font
    sound = __pygame__.mixer
    draw = __pygame__.draw
    surface = __pygame__.surface
    additive_blend = __pygame__.BLEND_RGBA_ADD
    subtractive_blend = __pygame__.BLEND_RGBA_SUB
    multiplicitive_blend = __pygame__.BLEND_RGBA_MULT
    event = __pygame__.event
    event_quit = __pygame__.QUIT
    quit_engine = __pygame__.quit
    key = __pygame__.key
    transform = __pygame__.transform
    mask = __pygame__.mask
    Mask = __pygame__.Mask
    mouse = __pygame__.mouse


class Sprite:
    @enforced_typing
    def __init__(
        self,
        image: str | __source__.surface.Surface,
        x: int | float,
        y: int | float,
        relative_size_x: int | float = 1,
        relative_size_y: int | float = 1,
        rotate_load: int = 1,
    ):
        if not WINDOW_INITALIZED:
            raise SurfaceError("Cannot initalize a sprite without a surface.")
        if not isinstance(image, str):
            self.image = image.convert_alpha()
        else:
            self.image = __source__.img.load(image).convert_alpha()
        size = (
            self.image.get_width() * relative_size_x,
            self.image.get_height() * relative_size_y,
        )
        self.image = __source__.transform.scale(self.image, size)
        self.image.convert_alpha()
        self.x = x
        self.y = y

        self.mask_rotations: dict[int, __source__.Mask] = {}
        self.sprite_rotations: dict[int, __source__.surface.Surface] = {}

        if rotate_load < 1:
            raise ValueError("rotate_load must be at least 1.")

        times = 360 * rotate_load + 1
        parts = 1 / rotate_load
        for rotate in range(times):
            self.sprite_rotations[parts * rotate] = __source__.transform.rotate(
                self.image, rotate / rotate_load
            )
            self.mask_rotations[parts * rotate] = __source__.mask.from_surface(
                __source__.transform.rotate(self.image, rotate / rotate_load)
            )

    @enforced_typing
    def update_image(self, new_image: str, rotate_load: int = 1):
        self.image = new_image

        if rotate_load < 1:
            raise ValueError("rotate_load must be at least 1.")

        times = 360 * rotate_load + 1
        parts = 1 / rotate_load
        for rotate in range(times):
            self.sprite_rotations[parts * rotate] = __source__.transform.rotate(
                self.image, rotate / rotate_load
            )
            self.mask_rotations[parts * rotate] = __source__.mask.from_surface(
                __source__.transform.rotate(self.image, rotate / rotate_load)
            )

    @staticmethod
    def colliding(
        sprite1,
        rotation_1: int | float,
        sprite2,
        rotation_2: int | float,
    ) -> bool:
        sprite1: Sprite  # need typehints at the declaration code level
        sprite2: Sprite
        if rotation_1 not in sprite1.mask_rotations:
            raise RotationLoadError(
                "Invalid rotation inputed. For more rotations, use the rotation_load parameter from the Sprite class."
            )
        if rotation_2 not in sprite2.mask_rotations:
            raise RotationLoadError(
                "Invalid rotation inputed. For more rotations, use the rotation_load parameter from the Sprite class."
            )

        mask1: __source__.Mask = sprite1.mask_rotations[rotation_1]
        mask2: __source__.Mask = sprite2.mask_rotations[rotation_2]
        image1: __source__.surface.Surface = sprite1.sprite_rotations[rotation_1]
        image2: __source__.surface.Surface = sprite2.sprite_rotations[rotation_2]

        sprite1_pos = image1.get_rect(center=(sprite1.x, sprite1.y))
        sprite2_pos = image2.get_rect(center=(sprite2.x, sprite2.y))
        offset = (sprite1_pos[0] - sprite2_pos[0], sprite1_pos[1] - sprite2_pos[1])
        if mask1.overlap_area(mask2, offset):
            return True
        else:
            return False
        

class Key:
    key_0 = 48
    key_1 = 49
    key_2 = 50
    key_3 = 51
    key_4 = 52
    key_5 = 53
    key_6 = 54
    key_7 = 55
    key_8 = 56
    key_9 = 57
    key_AMPERSAND = 38
    key_ASTERISK = 42
    key_AT = 64
    key_BACKQUOTE = 96
    key_BACKSLASH = 92
    key_BACKSPACE = 8
    key_CAPSLOCK = 1073741881
    key_CARET = 94
    key_COLON = 58
    key_COMMA = 44
    key_DELETE = 127
    key_DOLLAR = 36
    key_DOWN = 1073741905
    key_END = 1073741901
    key_EQUALS = 61
    key_ESCAPE = 27
    key_EXCLAIM = 33
    key_F1 = 1073741882
    key_F2 = 1073741883
    key_F3 = 1073741884
    key_F4 = 1073741885
    key_F5 = 1073741886
    key_F6 = 1073741887
    key_F7 = 1073741888
    key_F8 = 1073741889
    key_F9 = 1073741890
    key_F10 = 1073741891
    key_F11 = 1073741892
    key_F12 = 1073741893
    key_GREATER = 62
    key_HASH = 35
    key_HELP = 1073741941
    key_HOME = 1073741898
    key_INSERT = 1073741897
    key_KP_0 = 1073741922
    key_KP_1 = 1073741913
    key_KP_2 = 1073741914
    key_KP_3 = 1073741915
    key_KP_4 = 1073741916
    key_KP_5 = 1073741917
    key_KP_6 = 1073741918
    key_KP_7 = 1073741919
    key_KP_8 = 1073741920
    key_KP_9 = 1073741921
    key_KP_DIVIDE = 1073741908
    key_KP_ENTER = 1073741912
    key_KP_EQUALS = 1073741927
    key_KP_MINUS = 1073741910
    key_KP_MULTIPLY = 1073741909
    key_KP_PERIOD = 1073741923
    key_KP_PLUS = 1073741911
    key_LALT = 1073742050
    key_LCTRL = 1073742048
    key_LEFT = 1073741904
    key_LEFTBRACKET = 91
    key_LEFTPAREN = 40
    key_LESS = 60
    key_LSHIFT = 1073742049
    key_MENU = 1073741942
    key_MINUS = 45
    key_NUMLOCK = 1073741907
    key_PAGEDOWN = 1073741902
    key_PAGEUP = 1073741899
    key_PAUSE = 1073741896
    key_PERCENT = 37
    key_PERIOD = 46
    key_PLUS = 43
    key_PRINTSCREEN = 1073741894
    key_QUESTION = 63
    key_QUOTE = 39
    key_QUOTEDBL = 34
    key_RALT = 1073742054
    key_RCTRL = 1073742052
    key_RETURN = 13
    key_RIGHT = 1073741903
    key_RIGHTBRACKET = 93
    key_RIGHTPAREN = 41
    key_RSHIFT = 1073742053
    key_SCROLLLOCK = 1073741895
    key_SEMICOLON = 59
    key_SLASH = 47
    key_SPACE = 32
    key_TAB = 9
    key_UNDERSCORE = 95
    key_UP = 1073741906
    key_a = 97
    key_b = 98
    key_c = 99
    key_d = 100
    key_e = 101
    key_f = 102
    key_g = 103
    key_h = 104
    key_i = 105
    key_j = 106
    key_k = 107
    key_l = 108
    key_m = 109
    key_n = 110
    key_o = 111
    key_p = 112
    key_q = 113
    key_r = 114
    key_s = 115
    key_t = 116
    key_u = 117
    key_v = 118
    key_w = 119
    key_x = 120
    key_y = 121
    key_z = 122


class Keyboard:
    @staticmethod
    @enforced_typing
    def is_pressed(key: int) -> bool:
        """
        Checks if a key is pressed.
        """
        return __source__.key.get_pressed()[key]

    @staticmethod
    def get_pressed_keys() -> list[int]:
        """
        Gets a list of currently pressed keys.
        """
        return [i for i, pressed in enumerate(__source__.key) if pressed]

    @staticmethod
    def update():
        """
        Updates the keyboard state.
        This should be called every frame to ensure the keyboard state is up to date.
        """
        __source__.key.get_pressed()


class Color(tuple):
    @enforced_typing
    def __new__(cls, r: int | float, g: int | float, b: int | float):
        return super().__new__(cls, (r, g, b))

    @property
    def r(self):
        return self[0]

    @property
    def g(self):
        return self[1]

    @property
    def b(self):
        return self[2]


RED = Color(255, 0, 0)
ORANGE = Color(255, 125, 0)
YELLOW = Color(255, 255, 0)
GREEN = Color(0, 255, 0)
TURQUOISE = Color(0, 255, 125)
CYAN = Color(0, 255, 255)
BLUE = Color(0, 0, 255)
WHITE = Color(255, 255, 255)
PURPLE = Color(125, 0, 255)
PINK = Color(255, 0, 125)
BROWN = Color(125, 75, 0)
GRAY = Color(125, 125, 125)
LIGHT_GRAY = Color(200, 200, 200)
DARK_GRAY = Color(50, 50, 50)
BLACK = Color(0, 0, 0)


class mouse:
    x:int = -1
    y:int = -1
    
    @staticmethod
    @enforced_typing
    def is_pressed(button: int) -> bool:
        """
        Checks if a mouse button is pressed.
        """
        return __source__.mouse.get_pressed()[button]
    
    @classmethod
    @enforced_typing
    def update(cls):
        """
        Updates the mouse state.
        This should be called every frame to ensure the mouse state is up to date.
        """
        __source__.mouse.get_pressed()
        points = __source__.mouse.get_pos()
        cls.x = points[0]
        cls.y = points[1]
        




def CreateWindow(
    width: int,
    height: int,
    caption: str = "window",
    color: Color = WHITE,
):
    """
    Initalizes a new Window class.
    """
    return Window(width, height, caption, color)


class Window:
    __internal_dp__ = __source__.display
    clock = __pygame__.time.Clock()
    __main_loop__ = lambda _: ()

    @enforced_typing
    def __new__(
        cls,
        width: int,
        height: int,
        caption: str = "window",
        color: Color = WHITE,
    ):
        global WINDOW_INITALIZED
        WINDOW_INITALIZED = True
        cls.__window__ = cls.__internal_dp__.set_mode((width, height))
        cls.__internal_dp__.set_caption(caption)
        cls.__color__ = color
        return super().__new__(cls)

    @enforced_typing
    def DrawRect(
        self,
        color: Color,
        x: int | float,
        y: int | float,
        size_x: int | float,
        size_y: int | float,
        opacity: int | float = 255,
        blend_type: str = "None",
        rotation: int | float = 0,
    ):
        surf = __source__.surface.Surface((size_x, size_y)).convert_alpha()
        surf.fill(color)
        surf.set_alpha(opacity)
        surf = __source__.transform.rotate(surf, rotation)
        pos = surf.get_rect(center=(x, y))
        match blend_type:
            case "None":
                self.__window__.blit(surf, pos)
            case "Additive":
                self.__window__.blit(surf, pos, special_flags=__source__.additive_blend)
            case "Subtract":
                self.__window__.blit(
                    surf, pos, special_flags=__source__.subtractive_blend
                )
            case "Multiply":
                self.__window__.blit(
                    surf, pos, special_flags=__source__.multiplicitive_blend
                )
            case _:
                raise ValueError(
                    f"Invalid blend type: {blend_type}. "
                    "Valid types are: None, Additive, Subtract, Multiply."
                )

    @enforced_typing
    def DrawSprite(
        self,
        sprite: Sprite,
        opacity: int | float = 255,
        rotation: int | float = 0,
        blend_type: str = "None",
    ):
        if not rotation in sprite.mask_rotations:
            raise RotationLoadError(
                "Invalid rotation inputed. For more rotations, use the rotation_load parameter from the Sprite class."
            )
        shallow = sprite.sprite_rotations.copy()
        surf = shallow[rotation]
        surf.set_alpha(opacity)
        pos = surf.get_rect(center=(sprite.x, sprite.y))

        match blend_type:
            case "None":
                self.__window__.blit(surf, pos)
            case "Additive":
                self.__window__.blit(surf, pos, special_flags=__source__.additive_blend)
            case "Subtract":
                self.__window__.blit(
                    surf, pos, special_flags=__source__.subtractive_blend
                )
            case "Multiply":
                self.__window__.blit(
                    surf, pos, special_flags=__source__.multiplicitive_blend
                )
            case _:
                raise ValueError(
                    f"Invalid blend type: {blend_type}. "
                    "Valid types are: None, Additive, Subtract, Multiply."
                )

    def EntryPoint(self, fget):
        """
        Decorator for the main loop of the game.
        This function will be called every frame.
        """
        self.__main_loop__ = fget
        self.start()

    @property
    def width(self):
        return self.__window__.get_width()

    @property
    def height(self):
        return self.__window__.get_height()

    @property
    def main_loop(self):
        self.__main_loop__.__get__(self)()

    @main_loop.setter
    def main_loop(self, function):
        self.__main_loop__ = function

    def start(self):
        running = True
        while running:
            for event in __source__.event.get():
                if event.type == __source__.event_quit:
                    running = False

            self.__window__.fill(self.__color__)
            mouse.update()
            self.main_loop
            __source__.display.flip()
            Keyboard.update()
            self.clock.tick(FPS)
        __source__.quit_engine()


del __pygame__
