from typing import Dict, List


class RowLevelSecurity:
    def __init__(self) -> None:
        self.roles: Dict[str, str] = {}

    def define_region_analyst(self, region_field: str = "Region") -> None:
        self.roles["RegionAnalyst"] = f"USERNAME() = DimCountry[{region_field}]"

    def define_country_analyst(self, country_field: str = "Country") -> None:
        self.roles["CountryAnalyst"] = f"USERNAME() = DimCountry[{country_field}]"

    def define_global_viewer(self) -> None:
        self.roles["GlobalViewer"] = "TRUE"

    def to_power_bi_roles(self) -> List[Dict]:
        return [
            {"name": name, "filter": expr}
            for name, expr in self.roles.items()
        ]
