import argparse
from tabulate import tabulate

from domain.report.emploee_perfomance_report.emploee_perfomance_report_generator import EmploeePerfomanceReportGenerator
from domain.report.emploee_perfomance_report.generate_emploee_report import GenerateEmploeeReport


if __name__  == "__main__":
    parser = argparse.ArgumentParser(
                        prog='ProgramName',
                        description='What the program does',
                        epilog='Text at the bottom of help')

    parser.add_argument('--files', nargs='+')
    parser.add_argument('--report')
    args = parser.parse_args()
    table, indecies = EmploeePerfomanceReportGenerator().generate(GenerateEmploeeReport(args.files, args.report))
    values = zip(indecies, table['performance'])
    print(tabulate(values, headers=["position", "performance"]))