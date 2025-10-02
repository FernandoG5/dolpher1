# defin/assets.py
from pathlib import Path
import pygame

def _ensure_pygame():
    if not pygame.get_init():
        pygame.init()

def _find_asset_dir():
    # busca en ubicaciones plausibles
    candidates = [
        Path(__file__).parent.parent / "imagenes",
        Path(__file__).parent / "imagenes",
        Path.cwd() / "imagenes",
        Path(__file__).parent.parent / "dolpher-game" / "imagenes",
    ]
    for p in candidates:
        if p.exists():
            return p
    return Path.cwd()  # fallback -> usar cwd

def load_image(path, alpha=True):
    _ensure_pygame()
    try:
        if alpha:
            return pygame.image.load(str(path)).convert_alpha()
        else:
            return pygame.image.load(str(path)).convert()
    except Exception as e:
        print(f"[assets] Error cargando imagen {path}: {e}")
        surf = pygame.Surface((48,48), pygame.SRCALPHA if alpha else 0)
        surf.fill((255,0,255,128) if alpha else (255,0,255))
        return surf

def load_all_images(tile_size, width, height):
    asset_dir = _find_asset_dir()
    imgs = {}
    imgs['frog'] = load_image(asset_dir / "DELFIN.png")
    imgs['car']  = load_image(asset_dir / "BARCO.png")
    imgs['container'] = load_image(asset_dir / "CONTENEDOR.png")
    imgs['log']  = load_image(asset_dir / "TRONCO.png")
    imgs['turtle'] = load_image(asset_dir / "CONTENEDOR.png")
    imgs['home_frog'] = load_image(asset_dir / "MAR.png")
    imgs['background'] = load_image(asset_dir / "MAR.png", alpha=False)
    # escalar background a pantalla
    imgs['background'] = pygame.transform.scale(imgs['background'], (width, height))
    return imgs
