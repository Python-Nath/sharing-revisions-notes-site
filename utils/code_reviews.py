"""Approbations locales associées à des révisions Git immuables."""

from database.model import CodeApproval, Developer, User


def active_developers():
    return Developer.query.join(User).filter(User.is_ban.is_(False))


def required_reviews(developer_count):
    return min(2, max(0, developer_count - 1))


def review_status(proposal):
    active_ids = {developer.user_id for developer in active_developers()}
    approvals = CodeApproval.query.filter_by(revision=proposal.revision)
    votes = {approval.reviewer_id for approval in approvals} & (active_ids - {proposal.author_id})
    required = required_reviews(len(active_ids))
    approved = proposal.author_id in active_ids and len(votes) >= required
    return {"votes": len(votes), "required": required, "approved": approved}
