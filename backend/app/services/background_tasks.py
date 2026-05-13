from collections.abc import Awaitable, Callable

from fastapi import BackgroundTasks

AsyncTask = Callable[..., Awaitable[None]]


class BackgroundTaskDispatcher:
    def __init__(self, background_tasks: BackgroundTasks) -> None:
        self._background_tasks = background_tasks

    def enqueue(self, task: Callable[..., None], *args: object, **kwargs: object) -> None:
        self._background_tasks.add_task(task, *args, **kwargs)
