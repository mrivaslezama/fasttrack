import shlex
import random
import time


class SqlmapSimulator:
    def __init__(self, name, machine_context):
        self.name = name
        self.context = machine_context

    def run(self, args):
        try:
            tokens = shlex.split(args)
        except ValueError:
            return self._usage()

        url = None
        data = None
        cookie = None
        method = "GET"
        get_databases = False
        get_tables = False
        get_columns = False
        dump_table = False
        target_db = None
        target_table = None
        target_column = None
        level = 1
        risk = 1
        batch = False
        random_agent = False

        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok == "-u" and i + 1 < len(tokens):
                i += 1
                url = tokens[i]
            elif tok == "--url" and i + 1 < len(tokens):
                i += 1
                url = tokens[i]
            elif tok == "--data" and i + 1 < len(tokens):
                i += 1
                data = tokens[i]
                method = "POST"
            elif tok == "--cookie" and i + 1 < len(tokens):
                i += 1
                cookie = tokens[i]
            elif tok == "--dbs":
                get_databases = True
            elif tok == "--tables":
                get_tables = True
            elif tok == "--columns":
                get_columns = True
            elif tok == "--dump":
                dump_table = True
            elif tok == "-D" and i + 1 < len(tokens):
                i += 1
                target_db = tokens[i]
            elif tok == "-T" and i + 1 < len(tokens):
                i += 1
                target_table = tokens[i]
            elif tok == "-C" and i + 1 < len(tokens):
                i += 1
                target_column = tokens[i]
            elif tok == "--level" and i + 1 < len(tokens):
                i += 1
                try:
                    level = int(tokens[i])
                except ValueError:
                    pass
            elif tok == "--risk" and i + 1 < len(tokens):
                i += 1
                try:
                    risk = int(tokens[i])
                except ValueError:
                    pass
            elif tok == "--batch":
                batch = True
            elif tok == "--random-agent":
                random_agent = True
            elif tok == "-p" and i + 1 < len(tokens):
                i += 1
                pass
            elif tok == "--method" and i + 1 < len(tokens):
                i += 1
                method = tokens[i].upper()
            i += 1

        if not url:
            return self._usage()

        sqli_config = self.context.get("sqli", {})
        if not sqli_config:
            sqli_config = {
                "endpoint": url,
                "parameter": "id",
                "db_type": "MySQL",
                "injectable": True,
                "databases": ["information_schema", "mysql", "test_db"],
                "tables": {},
                "columns": {},
                "data": {}
            }

        injectable = sqli_config.get("injectable", True)
        parameter = sqli_config.get("parameter", "id")
        db_type = sqli_config.get("db_type", "MySQL")
        databases = sqli_config.get("databases", [])
        tables_map = sqli_config.get("tables", {})
        columns_map = sqli_config.get("columns", {})
        data_map = sqli_config.get("data", {})

        lines = []
        lines.append("[!] legal disclaimer: Usage of sqlmap for attacking targets without prior mutual consent is illegal.")
        lines.append("[!] It is the end user's responsibility to obey all applicable local, state and federal laws.")
        lines.append("[!] Developers assume no liability and are not responsible for any misuse or damage caused by this program")
        lines.append("")
        lines.append(f"[*] starting @ {time.strftime('%H:%M:%S')}")
        lines.append("")
        lines.append(f"[*] testing connection to the target URL")
        lines.append(f"[*] checking if the target is protected by some kind of WAF/IPS")
        lines.append(f"[*] the target URL is stable")
        lines.append(f"[*] testing if GET parameter '{parameter}' is dynamic")
        lines.append(f"[*] GET parameter '{parameter}' appears to be dynamic")
        lines.append(f"[*] heuristic (basic) test shows that GET parameter '{parameter}' might be injectable (possible DBMS: '{db_type}')")
        lines.append(f"[*] testing for SQL injection on GET parameter '{parameter}'")
        lines.append(f"[*] the test point is injectable with NoneOfNone redirect payload")
        lines.append(f"[*] testing '{db_type}' >= 5.0.12 AND time-based blind")
        lines.append(f"[*] GET parameter '{parameter}' is '{db_type}' >= 5.0.12 AND time-based blind injectable ")
        lines.append("")
        lines.append(f"for the remaining tests, do you want to include all tests for '{db_type}' providing optional level ({level}) and risk ({risk}) values? [Y/n] {'Y' if batch else 'Y'}")
        lines.append(f"[*] testing 'AND boolean-based blind - WHERE or HAVING clause'")
        lines.append(f"[*] GET parameter '{parameter}' is 'AND boolean-based blind - WHERE or HAVING clause' injectable")
        lines.append(f"[*] testing 'AND error-based - WHERE or HAVING clause'")
        lines.append(f"[*] GET parameter '{parameter}' is 'AND error-based - WHERE or HAVING clause' injectable")
        lines.append(f"[*] testing 'OR boolean-based blind - WHERE or HAVING clause'")
        lines.append(f"[*] GET parameter '{parameter}' is 'OR boolean-based blind - WHERE or HAVING clause' injectable")
        lines.append(f"[*] testing 'MySQL >= 5.0.12 AND time-based blind'")
        lines.append(f"[*] GET parameter '{parameter}' is 'MySQL >= 5.0.12 AND time-based blind' injectable")
        lines.append(f"[*] testing 'MySQL >= 5.0.12 time-based blind - ORDER, GROUP BY clause'")
        lines.append(f"[*] GET parameter '{parameter}' is 'MySQL >= 5.0.12 time-based blind - ORDER, GROUP BY clause' injectable")
        lines.append("")
        lines.append(f"Parameter: {parameter} (GET)")
        lines.append(f"    Type: boolean-based blind")
        lines.append(f"    Title: AND boolean-based blind - WHERE or HAVING clause")
        lines.append(f"    Type: error-based")
        lines.append(f"    Title: AND error-based - WHERE or HAVING clause")
        lines.append(f"    Type: time-based blind")
        lines.append(f"    Title: MySQL >= 5.0.12 AND time-based blind")
        lines.append("")
        lines.append(f"GET parameter '{parameter}' is vulnerable. Do you want to keep testing the others? [y/N] N")
        lines.append(f"sqlmap identified the following injection point(s):")
        lines.append(f"---")
        lines.append(f"Parameter: {parameter} (GET)")
        lines.append(f"    Type: boolean-based blind")
        lines.append(f"    Title: AND boolean-based blind - WHERE or HAVING clause")
        lines.append(f"    Type: error-based")
        lines.append(f"    Title: AND error-based - WHERE or HAVING clause")
        lines.append(f"    Type: time-based blind")
        lines.append(f"    Title: MySQL >= 5.0.12 AND time-based blind")
        lines.append(f"---")
        lines.append(f"back-end DBMS: {db_type}")

        if get_databases:
            lines.append(f"[*] fetching database names")
            lines.append(f"available databases [{len(databases)}]:")
            lines.append(f"[*]")
            for db in databases:
                lines.append(f"    [*] {db}")

        if get_tables and target_db:
            lines.append(f"[*] fetching tables for database: '{target_db}'")
            db_tables = tables_map.get(target_db, [])
            if not db_tables:
                db_tables = [f"table_{i}" for i in range(1, random.randint(3, 8))]
            lines.append(f"Database: {target_db}")
            lines.append(f"[{len(db_tables)} tables]")
            lines.append(f"+----+")
            for t in db_tables:
                lines.append(f"| {t} |")
            lines.append(f"+----+")

        if get_columns and target_db and target_table:
            lines.append(f"[*] fetching columns for table '{target_table}' in database '{target_db}'")
            cols = columns_map.get(f"{target_db}.{target_table}", [])
            if not cols:
                cols = ["id", "username", "password", "email"]
            lines.append(f"Database: {target_db}")
            lines.append(f"Table: {target_table}")
            lines.append(f"[{len(cols)} columns]")
            lines.append(f"+----+--------------+----------+")
            for idx, col in enumerate(cols, 1):
                lines.append(f"| {idx:<2} | {col:<12} | varchar(50) |")
            lines.append(f"+----+--------------+----------+")

        if dump_table and target_db and target_table:
            lines.append(f"[*] fetching data for table '{target_table}' in database '{target_db}'")
            rows = data_map.get(f"{target_db}.{target_table}", [])
            if not rows:
                rows = self._generate_sample_data(target_table)
            cols = columns_map.get(f"{target_db}.{target_table}", list(rows[0].keys()) if rows else ["id", "data"])

            col_widths = {}
            for col in cols:
                col_widths[col] = max(len(col), max((len(str(row.get(col, ""))) for row in rows), default=4))

            header = " + ".join(f"{col:<{col_widths[col]}}" for col in cols)
            separator = " + ".join("-" * col_widths[col] for col in cols)

            lines.append(f"+{separator.replace(' + ', '-+-')}+")
            lines.append(f"|{header.replace(' + ', ' | ')}|")
            lines.append(f"+{separator.replace(' + ', '-+-')}+")
            for row in rows:
                row_str = " | ".join(f"{str(row.get(col, '')):<{col_widths[col]}}" for col in cols)
                lines.append(f"|{row_str}|")
            lines.append(f"+{separator.replace(' + ', '-+-')}+")
            lines.append(f"")
            lines.append(f"[{len(rows)} rows]")

        lines.append("")
        lines.append(f"[*] ending @ {time.strftime('%H:%M:%S')}")

        return "\n".join(lines)

    def _generate_sample_data(self, table_name):
        if "user" in table_name.lower():
            return [
                {"id": "1", "username": "admin", "password": "5f4dcc3b5aa765d61d8327deb882cf99", "email": "admin@example.com"},
                {"id": "2", "username": "admin2", "password": "e10adc3949ba59abbe56e057f20f883e", "email": "admin2@example.com"},
                {"id": "3", "username": "test", "password": "098f6bcd4621d373cade4e832627b4f6", "email": "test@example.com"},
            ]
        elif "config" in table_name.lower():
            return [
                {"id": "1", "key": "db_host", "value": "localhost"},
                {"id": "2", "key": "db_name", "value": "app_db"},
                {"id": "3", "key": "debug", "value": "true"},
            ]
        else:
            return [
                {"id": "1", "name": "item_1", "value": "sample_data_1"},
                {"id": "2", "name": "item_2", "value": "sample_data_2"},
                {"id": "3", "name": "item_3", "value": "sample_data_3"},
            ]

    def _usage(self):
        return (
            "Usage: sqlmap [options]\n"
            "\n"
            "Options:\n"
            "  -u, --url=URL       Target URL (e.g. \"http://www.site.com/page.php?id=1\")\n"
            "  --data=DATA         Data string to be sent through POST\n"
            "  --cookie=COOKIE     HTTP Cookie header\n"
            "  --dbs               Enumerate databases\n"
            "  --tables            Enumerate tables\n"
            "  --columns           Enumerate columns\n"
            "  --dump              Dump table entries\n"
            "  -D DB               Database to enumerate\n"
            "  -T TABLE            Table to enumerate\n"
            "  -C COL              Column to enumerate\n"
            "  --level=LEVEL       Level of tests to perform (1-5, default 1)\n"
            "  --risk=RISK         Risk of tests to perform (0-3, default 1)\n"
            "  --batch             Never ask for user input\n"
            "  --random-agent      Use a random HTTP User-Agent header\n"
        )
