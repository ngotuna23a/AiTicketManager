from app.schemas.tickets import Priority, Stats, Status


class DashboardService:
    def __init__(self, repo):
        self.repo = repo

    def stats(self) -> Stats:
        statuses, priorities = self.repo.counts()
        return Stats(total=sum(statuses.values()), by_status={s.value: statuses.get(s.value, 0) for s in Status}, by_priority={p.value: priorities.get(p.value, 0) for p in Priority})
