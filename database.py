import uuid
from typing import Optional, Tuple

import aiomysql

from config import settings

class Database:
    async def _connect(self):
        return await aiomysql.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            db=settings.DB_NAME,
            autocommit=True,
        )

    async def init_db(self):
        """Initialize database schema."""
        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                await cur.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        user_id BIGINT PRIMARY KEY,
                        status VARCHAR(20) NOT NULL DEFAULT 'idle',
                        partner_id BIGINT DEFAULT NULL,
                        gender VARCHAR(20) NOT NULL DEFAULT 'not_specified',
                        target_gender VARCHAR(20) NOT NULL DEFAULT 'any',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                await cur.execute("""
                    CREATE TABLE IF NOT EXISTS anonymous_links (
                        user_id BIGINT PRIMARY KEY,
                        token CHAR(32) NOT NULL UNIQUE
                    )
                """)
        finally:
            conn.close()

    async def get_user_status(self, user_id: int) -> Tuple[str, Optional[int]]:
        """Get state and current partner_id for a user."""
        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                await cur.execute(
                    "SELECT status, partner_id FROM users WHERE user_id = %s", (user_id,)
                )
                row = await cur.fetchone()
                if row:
                    return row[0], row[1]

                await cur.execute(
                    "INSERT INTO users (user_id, status) VALUES (%s, 'idle')", (user_id,)
                )
                return "idle", None
        finally:
            conn.close()

    async def get_user_info(self, user_id: int) -> Tuple[str, Optional[int], str, str]:
        """Get full status, partner_id, gender, and target_gender for a user."""
        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                await cur.execute(
                    "SELECT status, partner_id, gender, target_gender FROM users WHERE user_id = %s", (user_id,)
                )
                row = await cur.fetchone()
                if row:
                    return row[0], row[1], row[2], row[3]

                await cur.execute(
                    "INSERT INTO users (user_id, status, gender, target_gender) VALUES (%s, 'idle', 'not_specified', 'any')", (user_id,)
                )
                return "idle", None, "not_specified", "any"
        finally:
            conn.close()

    async def set_gender(self, user_id: int, gender: str):
        """Set user's gender ('male' or 'female')."""
        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                await cur.execute(
                    "INSERT INTO users (user_id, gender) VALUES (%s, %s) "
                    "ON DUPLICATE KEY UPDATE gender = %s",
                    (user_id, gender, gender)
                )
        finally:
            conn.close()

    async def set_target_gender(self, user_id: int, target_gender: str):
        """Set user's preferred partner gender ('male', 'female', or 'any')."""
        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                await cur.execute(
                    "INSERT INTO users (user_id, target_gender) VALUES (%s, %s) "
                    "ON DUPLICATE KEY UPDATE target_gender = %s",
                    (user_id, target_gender, target_gender)
                )
        finally:
            conn.close()

    async def start_search(self, user_id: int) -> Optional[int]:
        """
        Search for a waiting partner considering gender preferences.
        If a partner is found, connect them both and return partner_id.
        Otherwise, mark user as 'searching' and return None.
        """
        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                await conn.begin()

                await cur.execute(
                    "SELECT gender, target_gender FROM users WHERE user_id = %s", (user_id,)
                )
                row = await cur.fetchone()
                if row:
                    my_gender, my_target = row[0], row[1]
                else:
                    my_gender, my_target = 'not_specified', 'any'

                await cur.execute(
                    """
                    SELECT user_id FROM users
                    WHERE status = 'searching' AND user_id != %s
                      AND (%s = 'any' OR gender = %s)
                      AND (target_gender = 'any' OR target_gender = %s)
                    LIMIT 1
                    """,
                    (user_id, my_target, my_target, my_gender)
                )
                row = await cur.fetchone()

                if row:
                    partner_id = row[0]
                    await cur.execute(
                        "UPDATE users SET status = 'chatting', partner_id = %s WHERE user_id = %s",
                        (partner_id, user_id)
                    )
                    await cur.execute(
                        "UPDATE users SET status = 'chatting', partner_id = %s WHERE user_id = %s",
                        (user_id, partner_id)
                    )
                    await conn.commit()
                    return partner_id
                else:
                    await cur.execute(
                        "INSERT INTO users (user_id, status) VALUES (%s, 'searching') "
                        "ON DUPLICATE KEY UPDATE status = 'searching', partner_id = NULL",
                        (user_id,)
                    )
                    await conn.commit()
                    return None
        finally:
            conn.close()

    async def cancel_search(self, user_id: int) -> bool:
        """Cancel searching status."""
        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                await cur.execute(
                    "SELECT status FROM users WHERE user_id = %s", (user_id,)
                )
                row = await cur.fetchone()
                if row and row[0] == "searching":
                    await cur.execute(
                        "UPDATE users SET status = 'idle', partner_id = NULL WHERE user_id = %s",
                        (user_id,)
                    )
                    return True
                return False
        finally:
            conn.close()

    async def end_chat(self, user_id: int) -> Optional[int]:
        """
        End active chat session for user and partner.
        Returns the former partner's user_id if disconnected.
        """
        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                await conn.begin()
                await cur.execute(
                    "SELECT partner_id FROM users WHERE user_id = %s AND status = 'chatting'",
                    (user_id,)
                )
                row = await cur.fetchone()

                if row and row[0]:
                    partner_id = row[0]
                    await cur.execute(
                        "UPDATE users SET status = 'idle', partner_id = NULL WHERE user_id = %s",
                        (user_id,)
                    )
                    await cur.execute(
                        "UPDATE users SET status = 'idle', partner_id = NULL WHERE user_id = %s",
                        (partner_id,)
                    )
                    await conn.commit()
                    return partner_id

                await cur.execute(
                    "UPDATE users SET status = 'idle', partner_id = NULL WHERE user_id = %s",
                    (user_id,)
                )
                await conn.commit()
                return None
        finally:
            conn.close()

    async def connect_direct_users(self, user1_id: int, user2_id: int) -> bool:
        """Connect two users directly (e.g. via anonymous link)."""
        if user1_id == user2_id:
            return False

        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                await conn.begin()
                await cur.execute(
                    "SELECT user_id, status FROM users WHERE user_id IN (%s, %s)", (user1_id, user2_id)
                )
                rows = await cur.fetchall()
                status_map = {r[0]: r[1] for r in rows}

                if status_map.get(user1_id) == 'chatting' or status_map.get(user2_id) == 'chatting':
                    await conn.rollback()
                    return False

                await cur.execute(
                    "INSERT INTO users (user_id, status, partner_id) VALUES (%s, 'chatting', %s) "
                    "ON DUPLICATE KEY UPDATE status = 'chatting', partner_id = %s",
                    (user1_id, user2_id, user2_id)
                )
                await cur.execute(
                    "INSERT INTO users (user_id, status, partner_id) VALUES (%s, 'chatting', %s) "
                    "ON DUPLICATE KEY UPDATE status = 'chatting', partner_id = %s",
                    (user2_id, user1_id, user1_id)
                )
                await conn.commit()
                return True
        finally:
            conn.close()

    async def get_or_create_link_token(self, user_id: int) -> str:
        """Return a stable, opaque token for the user's anonymous link."""
        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                for _ in range(3):
                    token = uuid.uuid4().hex
                    await cur.execute(
                        "INSERT INTO anonymous_links (user_id, token) VALUES (%s, %s) "
                        "ON DUPLICATE KEY UPDATE token = token",
                        (user_id, token),
                    )
                    await cur.execute(
                        "SELECT token FROM anonymous_links WHERE user_id = %s",
                        (user_id,),
                    )
                    row = await cur.fetchone()
                    if row:
                        return row[0]

                raise RuntimeError("Unable to create an anonymous link token.")
        finally:
            conn.close()

    async def get_link_owner(self, token: str) -> Optional[int]:
        """Resolve an anonymous-link token to its owner."""
        conn = await self._connect()
        try:
            async with conn.cursor() as cur:
                await cur.execute(
                    "SELECT user_id FROM anonymous_links WHERE token = %s",
                    (token,),
                )
                row = await cur.fetchone()
                return row[0] if row else None
        finally:
            conn.close()

db = Database()