import datetime
import jwt
from main import app
from fastapi.testclient import TestClient
from freezegun import freeze_time
from settings import settings



def dt_now():
    return datetime.datetime.now(datetime.timezone.utc)



T0_STR = "2025-12-26 12:00:00+00:00"
t0_dt = datetime.datetime.fromisoformat(T0_STR)
t0_ts = int(t0_dt.timestamp())


def test_a():
    with freeze_time(T0_STR) as froze_time:
        time_now = dt_now()
        client = TestClient(app)
        response = client.post("/login",
                               json={"username": settings.USER_USERNAME,
                                     "password": settings.USER_PASSWORD})
        assert time_now == datetime.datetime(2025, 12, 26, 12,
                                                tzinfo=datetime.timezone.utc)
        assert response.status_code == 200
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        assert client.get("/me", headers=headers).status_code == 200
        exact_expire = datetime.datetime.fromisoformat(T0_STR) + datetime.timedelta(seconds=settings.ACCESS_TTL_SECONDS)
        final_death = exact_expire + datetime.timedelta(seconds=settings.LEEWAY_SECONDS)
        froze_time.move_to(exact_expire - datetime.timedelta(seconds=1))
        assert client.get("/me", headers=headers).status_code == 200
        froze_time.move_to(final_death - datetime.timedelta(seconds=1))
        assert client.get("/me", headers=headers).status_code == 200
        froze_time.move_to(final_death + datetime.timedelta(seconds=1))
        assert client.get("/me", headers=headers).status_code == 401


def test_b():
    future_time = dt_now()
    with freeze_time(T0_STR) as froze_time:
        assert future_time != datetime.datetime.now()
        client = TestClient(app)
        payload = {
            "sub":settings.USER_USERNAME,
            "iat":t0_ts,
            "nbf":t0_ts + 60,
            "exp":t0_ts + settings.ACCESS_TTL_SECONDS
        }
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        headers = {"Authorization": f"Bearer {token}"}
        froze_time.move_to(t0_dt + datetime.timedelta(seconds=settings.LEEWAY_SECONDS - 1))
        assert client.get("/me", headers=headers).status_code == 401
        froze_time.move_to(t0_dt + datetime.timedelta(seconds=settings.LEEWAY_SECONDS + 1))
        assert client.get("/me", headers=headers).status_code == 200



def test_c():
    with freeze_time(T0_STR):
        client = TestClient(app)
        payload = {
            "sub": settings.USER_USERNAME,
            "iat": t0_ts + 60,
            "nbf": t0_ts - 1,
            "exp": (t0_ts + 60) + settings.ACCESS_TTL_SECONDS
        }
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/me", headers=headers)
        assert response.status_code == 401
        detail = response.json()
        assert detail == {'detail': 'Token is invalid'} or \
               detail == {'detail': 'Token verification failed'}



def test_d():
    with freeze_time(T0_STR):
        client = TestClient(app)
        # Битый токен
        bad_sign_token = jwt.encode({"sub": "hacker"}, "wrong-secret-123", algorithm=settings.ALGORITHM)
        response = client.get("/me", headers={"Authorization": f"Bearer {bad_sign_token}"})
        assert response.status_code == 401

        # Токен без клейма
        token = jwt.encode({"sub": "failed"}, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        response = client.get("/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 401

        # Нет заголовка
        response = client.get("/me")
        assert response.status_code == 401

        # Неверный формат токена
        response = client.get("/me", headers={"Authorization": "Bearer not"})
        assert response.status_code == 401
