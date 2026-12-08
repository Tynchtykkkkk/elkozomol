import math

from .models import Report, StatusHistory


def record_status(report, new_status, user, comment="", old_status=""):
    return StatusHistory.objects.create(report=report, old_status=old_status, new_status=new_status,
                                        changed_by=user, comment=comment[:300])


def haversine_m(lat1, lng1, lat2, lng2):
    r = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def find_nearby(lat, lng, category, radius=300):
    dlat = radius / 111000
    dlng = radius / (111000 * max(math.cos(math.radians(lat)), 0.1))
    qs = Report.objects.filter(lat__range=(lat - dlat, lat + dlat), lng__range=(lng - dlng, lng + dlng),
                               category=category).exclude(status__in=["solved", "rejected"])
    return [r for r in qs[:50] if haversine_m(lat, lng, r.lat, r.lng) <= radius][:5]
