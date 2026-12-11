from playwright.sync_api import Page, Response


class CompanyPage:
    URL = "https://mb.io/en-AE/company"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.heading = page.get_by_role("heading", name="Why MultiBank Group?")
        self.introduction = page.get_by_text(
            "For nearly two decades, MultiBank has built a reputation as one of "
            "the world’s most trusted financial institutions. With a foundation "
            "rooted in regulation, transparency, and technological excellence, "
            "we continue to serve millions of clients across the globe with "
            "integrity and ambition.",
            exact=True,
        )
        self.annual_turnover_stat = page.get_by_text("$2 trillion", exact=True)
        self.customers_stat = page.get_by_text("4,000,000+", exact=True)
        self.offices_stat = page.get_by_text("25+", exact=True)
        self.global_leadership_heading = page.get_by_role(
            "heading", name="A tradition of global leadership"
        )
        self.global_leadership_text = page.get_by_text(
            "Founded in 2005, MultiBank has grown into one of the largest "
            "financial groups worldwide, driven by a commitment to trust, "
            "compliance, and innovation. Our global presence reflects the "
            "confidence customers, partners, and institutions place in us.",
            exact=True,
        )
        self.innovation_heading = page.get_by_role(
            "heading", name="Innovation with purpose"
        )
        self.innovation_text = page.get_by_text(
            "We believe technology should simplify finance. Everything we build "
            "is designed to empower users with clarity, security, and "
            "accessibility, evolving with the market while keeping clients at "
            "the center.",
            exact=True,
        )
        self.integrity_heading = page.get_by_role(
            "heading", name="Integrity built into every decision"
        )
        self.integrity_text = page.get_by_text(
            "Trust is earned through consistent action. Through rigorous risk "
            "management and transparent communication, we prioritise stability, "
            "upholding the highest standards across every jurisdiction we "
            "operate in.",
            exact=True,
        )
        self.strength_heading = page.get_by_role(
            "heading", name="The strength behind MultiBank Group"
        )
        self.regulation_text = page.get_by_text(
            "MultiBank operates under strict global oversight to ensure "
            "transparency, compliance, and client protection.",
            exact=True,
        )
        self.track_record_text = page.get_by_text(
            "With years of global experience, we've remained resilient and "
            "reliable through every market cycle.",
            exact=True,
        )
        self.security_text = page.get_by_text(
            "Institution-grade infrastructure and strong risk controls "
            "safeguard client assets and ensure trusted governance.",
            exact=True,
        )

    def open(self) -> Response | None:
        return self.page.goto(self.URL)
