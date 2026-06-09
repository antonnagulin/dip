from fastapi import Request


def set_flash(request: Request, category: str, message: str) -> None:
    flashes = request.session.get("flashes", [])
    flashes.append({"category": category, "message": message})
    request.session["flashes"] = flashes


def pop_flashes(request: Request) -> list[dict[str, str]]:
    flashes = request.session.pop("flashes", [])
    return flashes
