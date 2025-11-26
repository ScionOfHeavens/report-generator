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
    parser.add_argument('--report', nargs=1)
    # args = vars(parser.parse_args(sys.argv))
    lstring = r'--files C:\Users\webda\Downloads\employees1.csv C:\Users\webda\Downloads\employees2.csv --report performance'.split()
    args = vars(parser.parse_args(lstring))
    table, indecies = EmploeePerfomanceReportGenerator().generate(GenerateEmploeeReport(args["files"], args["report"][0]))
    values = zip(indecies, table['performance'])
    print(tabulate(values, headers=["position", "performance"]))