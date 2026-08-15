"""HTTP-клієнт API /allUkraine/.

Публічний шлях:
https://nomer.org/allUkraine

Бібліотека requests:
https://requests.readthedocs.io/en/latest/

Django REST Framework:
https://www.django-rest-framework.org/
"""
from typing import Optional, Dict, Any, List
import requests


class APIClient:
    """REST-клієнт API «Вся Україна»."""

    def __init__(
        self,
        base_url: str = (
            "http://127.0.0.1:8000/allUkraine"
        ),
    ):
        self.base_url = base_url.rstrip("/")
        self.token: Optional[str] = None

    def set_token(self, token: str):
        self.token = token

    def _headers(self) -> Dict[str, str]:
        headers = {
            "Content-Type": "application/json",
        }
        if self.token:
            headers["Authorization"] = (
                f"Bearer {self.token}"
            )
        return headers

    def login(
        self, username: str, password: str,
    ) -> Dict[str, Any]:
        # JWT:
        # https://django-rest-framework-simplejwt.readthedocs.io/
        r = requests.post(
            f"{self.base_url}/auth/login/",
            json={
                "username": username,
                "password": password,
            },
            timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        self.token = data["access"]
        return data

    def get_me(self) -> Dict[str, Any]:
        r = requests.get(
            f"{self.base_url}/me/",
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        return r.json()

    def search_neighbors(
        self, **filters
    ) -> Dict[str, Any]:
        r = requests.get(
            f"{self.base_url}/search/",
            params=filters,
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        return r.json()

    def get_posts(
        self, scope: str = "building",
    ) -> List[Dict]:
        r = requests.get(
            f"{self.base_url}/posts/",
            params={"scope": scope},
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        if isinstance(data, dict):
            return data.get("results", data)
        return data

    def create_post(self, text: str) -> Dict:
        r = requests.post(
            f"{self.base_url}/posts/",
            json={"text": text},
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        return r.json()

    def get_announcements(
        self, scope: str = "building",
        ann_type: str = None,
    ) -> List[Dict]:
        params = {"scope": scope}
        if ann_type:
            params["type"] = ann_type
        r = requests.get(
            f"{self.base_url}/announcements/",
            params=params,
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        if isinstance(data, dict):
            return data.get("results", data)
        return data

    def create_announcement(
        self, title: str, text: str,
        announcement_type: str = "other",
        price: float = None,
        contact_phone: str = "",
    ) -> Dict:
        payload = {
            "title": title, "text": text,
            "announcement_type": announcement_type,
            "contact_phone": contact_phone,
        }
        if price is not None:
            payload["price"] = price
        r = requests.post(
            f"{self.base_url}/announcements/",
            json=payload,
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        return r.json()

    def get_chat_messages(
        self, after_id: int = None,
        limit: int = 30,
    ) -> List[Dict]:
        params = {"limit": limit}
        if after_id:
            params["after_id"] = after_id
        r = requests.get(
            f"{self.base_url}/chat/",
            params=params,
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        return r.json()

    def send_chat_message(
        self, text: str, reply_to: int = None,
    ) -> Dict:
        payload = {"text": text}
        if reply_to:
            payload["reply_to"] = reply_to
        r = requests.post(
            f"{self.base_url}/chat/",
            json=payload,
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        return r.json()

    def send_private_message(
        self, recipient_id: int, text: str,
    ) -> Dict:
        r = requests.post(
            f"{self.base_url}/messages/",
            json={
                "recipient_id": recipient_id,
                "text": text,
            },
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        return r.json()

    def get_conversation(
        self, with_user_id: int,
    ) -> List[Dict]:
        r = requests.get(
            f"{self.base_url}/messages/",
            params={"with_user": with_user_id},
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        if isinstance(data, dict):
            return data.get("results", data)
        return data

    def get_conversations(self) -> Dict:
        r = requests.get(
            f"{self.base_url}/conversations/",
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        return r.json()

    def mark_read(self, with_user_id: int) -> Dict:
        r = requests.post(
            f"{self.base_url}/messages/mark-read/",
            json={"with_user": with_user_id},
            headers=self._headers(), timeout=15,
        )
        r.raise_for_status()
        return r.json()


    def link_telegram(self, telegram_id: int) -> Dict:
        """Привʼязати Telegram ID до акаунта."""
        r = requests.post(
            f"{self.base_url}/telegram/link/",
            json={"telegram_id": telegram_id},
            headers=self._headers(),
            timeout=15,
        )
        r.raise_for_status()
        return r.json()
