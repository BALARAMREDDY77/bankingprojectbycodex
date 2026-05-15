import json

from redis.asyncio import Redis


class EventBroadcastService:
    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    async def publish(self, channel: str, event: dict) -> None:
        await self._redis.publish(self._channel(channel), json.dumps(event, default=str))

    async def subscribe(self, channel: str):
        pubsub = self._redis.pubsub()
        await pubsub.subscribe(self._channel(channel))
        return pubsub

    @staticmethod
    def _channel(channel: str) -> str:
        return f"events:{channel}"
