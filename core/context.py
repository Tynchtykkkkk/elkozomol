from accounts.permissions import is_admin, is_moderator

from .constants import CATEGORIES, CITIES
from .i18n import LANGS, build, get_lang


def site(request):
    lang = get_lang(request)
    T = build(lang)
    cats = {c: {"icon": v[0], "color": v[1], "label": T["cat_" + c]} for c, v in CATEGORIES.items()}
    statuses = {s: T["status_" + s] for s in ("new", "review", "progress", "solved", "rejected")}
    user = getattr(request, "user", None)
    return {
        "T": T, "LANG": lang, "LANGS": LANGS, "CATS": cats, "CAT": {c: T["cat_" + c] for c in CATEGORIES}, "ST": statuses,
        "IS_MOD": bool(user and is_moderator(user)), "IS_ADMIN": bool(user and is_admin(user)),
        "JS_DATA": {"T": T, "cats": cats, "status": statuses, "cities": {k: list(v) for k, v in CITIES.items()}},
    }
