from domain.report.emploee_perfomance_report.generate_emploee_report import GenerateEmploeeReport
from domain.report.report_generator import ReportGenerator
from domain.table.table import Table


class EmploeePerfomanceReportGenerator(ReportGenerator):
    def generate(self, cmd: GenerateEmploeeReport) -> dict:
        tables = [Table.from_csv(path) for path in cmd.csv_paths]
        table = Table.concat(tables)
        position = table["position"]
        mean_column = table[cmd.columnToSortandMean].astype(float)
        table = Table([position, mean_column])
        
        table = table.groupby(
            "position", 
            { cmd.columnToSortandMean: "mean" } )
        table = table.sort(cmd.columnToSortandMean, asceding=False)
        d = table.to_dict()
        return d, table.indecies
