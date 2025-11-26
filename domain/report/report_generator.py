from abc import abstractmethod

from domain.report.generate_report import GenerateReport


class ReportGenerator:
    @abstractmethod
    def generate(self, cmd: GenerateReport):
        pass
