from domain.report.generate_report import GenerateReport


class GenerateEmploeeReport(GenerateReport):
    __csv_paths: list[str]
    __columnToSortandAggregate: str

    @property
    def csv_paths(self):
        return list(self.__csv_paths)
    
    @property
    def columnToSortandMean(self):
        return self.__columnToSortandAggregate
    
    def __init__(self, csv_paths: list[str], columnToSortandAggregate: str) -> None:
        self.__csv_paths = csv_paths
        self.__columnToSortandAggregate = columnToSortandAggregate