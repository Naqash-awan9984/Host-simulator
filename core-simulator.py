from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
import random
import time
from datetime import datetime

# ----------------------------
# Log Directory
# ----------------------------

LOG_DIR = "/opt/HOST-SIMULATOR/logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Use absolute path for config file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE_PATH1 = os.path.join(BASE_DIR, "delay-config.json")
CONFIG_FILE_PATH2 = r"d:\BIPL\Simulators\HOST-SIMULATORS\delay-config.json"

# Use Path2 if it exists, otherwise try Path1
if os.path.exists(CONFIG_FILE_PATH2):
    DELAY_CONFIG_FILE = CONFIG_FILE_PATH2
else:
    DELAY_CONFIG_FILE = CONFIG_FILE_PATH1

# Write startup info to log
startup_log = os.path.join(LOG_DIR, f"simulator_{datetime.now().strftime('%Y-%m-%d')}.log")
with open(startup_log, "a", encoding="utf-8") as f:
    f.write(f"{datetime.now()} | STARTUP: BASE_DIR={BASE_DIR}\n")
    f.write(f"{datetime.now()} | STARTUP: CONFIG_FILE_PATH1={CONFIG_FILE_PATH1}\n")
    f.write(f"{datetime.now()} | STARTUP: CONFIG_FILE_PATH2={CONFIG_FILE_PATH2}\n")
    f.write(f"{datetime.now()} | STARTUP: Using DELAY_CONFIG_FILE={DELAY_CONFIG_FILE}\n")
    f.write(f"{datetime.now()} | STARTUP: File exists: {os.path.exists(DELAY_CONFIG_FILE)}\n")


def get_log_file():
    return os.path.join(LOG_DIR, f"simulator_{datetime.now().strftime('%Y-%m-%d')}.log")


def log(msg):
    timestamped_msg = f"{datetime.now()} | {msg}"
    print(timestamped_msg)
    with open(get_log_file(), "a", encoding="utf-8") as f:
        f.write(f"{timestamped_msg}\n")


def parse_bool(value, default=False):
    if isinstance(value, bool):
        return value

    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in ("true", "1", "yes", "y"):
            return True
        if normalized in ("false", "0", "no", "n"):
            return False

    return default


def parse_non_negative_number(value, default=0.0):
    try:
        parsed = float(value)
        return parsed if parsed >= 0 else default
    except (TypeError, ValueError):
        return default


def parse_non_negative_int(value, default=0):
    try:
        parsed = int(value)
        return parsed if parsed >= 0 else default
    except (TypeError, ValueError):
        return default


def load_delay_config():
    defaults = {
        "balance_inquiry": {
            "delay_enabled": False,
            "delay_seconds": 0,
            "delay_after_success_count": 0,
        },
        "internal_payment": {
            "delay_enabled": False,
            "delay_seconds": 0,
            "delay_after_success_count": 0,
        },
        "internal_title_fetch": {
            "delay_enabled": False,
            "delay_seconds": 0,
            "delay_after_success_count": 0,
        }
    }

    try:
        with open(DELAY_CONFIG_FILE, "r") as f:
            raw = json.load(f)
            log(f"DEBUG RAW JSON: {raw}")
    except Exception as exc:
        log(f"ERROR: Delay config read failed from {DELAY_CONFIG_FILE}, using defaults. error={exc}")
        return defaults

    log(f"DEBUG: raw.get('internal_payment')={raw.get('internal_payment')}")
    log(f"DEBUG: raw.get('internal_payment', {{}}).get('delay_enabled')={raw.get('internal_payment', {}).get('delay_enabled')}")

    result = {
        "balance_inquiry": {
            "delay_enabled": parse_bool(raw.get("balance_inquiry", {}).get("delay_enabled"), default=defaults["balance_inquiry"]["delay_enabled"]),
            "delay_seconds": parse_non_negative_number(raw.get("balance_inquiry", {}).get("delay_seconds"), default=defaults["balance_inquiry"]["delay_seconds"]),
            "delay_after_success_count": parse_non_negative_int(
                raw.get("balance_inquiry", {}).get("delay_after_success_count"),
                default=defaults["balance_inquiry"]["delay_after_success_count"],
            ),
        },
        "internal_payment": {
            "delay_enabled": parse_bool(raw.get("internal_payment", {}).get("delay_enabled"), default=defaults["internal_payment"]["delay_enabled"]),
            "delay_seconds": parse_non_negative_number(raw.get("internal_payment", {}).get("delay_seconds"), default=defaults["internal_payment"]["delay_seconds"]),
            "delay_after_success_count": parse_non_negative_int(
                raw.get("internal_payment", {}).get("delay_after_success_count"),
                default=defaults["internal_payment"]["delay_after_success_count"],
            ),
        },
        "internal_title_fetch": {
            "delay_enabled": parse_bool(raw.get("internal_title_fetch", {}).get("delay_enabled"), default=defaults["internal_title_fetch"]["delay_enabled"]),
            "delay_seconds": parse_non_negative_number(raw.get("internal_title_fetch", {}).get("delay_seconds"), default=defaults["internal_title_fetch"]["delay_seconds"]),
            "delay_after_success_count": parse_non_negative_int(
                raw.get("internal_title_fetch", {}).get("delay_after_success_count"),
                default=defaults["internal_title_fetch"]["delay_after_success_count"],
            ),
        }
    }
    
    log(f"CONFIG LOADED: balance_inquiry={result['balance_inquiry']}, internal_payment={result['internal_payment']}")
    return result


class HostSimulator(BaseHTTPRequestHandler):
    balance_inquiry_success_count = 0
    internal_payment_success_count = 0
    internal_title_fetch_success_count = 0
    account_title_map = {}
    account_title_candidates = [
        "SYED IRTAZA ALI",
        "ALI RAZA",
        "MUHAMMAD HAMZA",
        "AHMED KHAN",
        "FATIMA NOOR",
        "AYESHA SIDDIQUI",
        "USMAN QURESHI",
        "HINA JAVED",
    ]

    def do_POST(self):

        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode()

        try:
            request_json = json.loads(body)
        except:
            request_json = {}

        log("========================================")
        log(f"Endpoint: {self.path}")
        log(f"Headers: {dict(self.headers)}")
        log(f"Request: {request_json}")

        # Load delay configuration
        delay_config = load_delay_config()
        log(f"DEBUG: Full delay_config loaded: {delay_config}")

        # Determine endpoint and get corresponding config
        endpoint_type = None
        endpoint_config = None
        success_count = 0

        if self.path == "/BIWS/MBTransactions/MessageBroker/BalanceInquiry":
            endpoint_type = "balance_inquiry"
            endpoint_config = delay_config.get("balance_inquiry", {})
            success_count = HostSimulator.balance_inquiry_success_count
            log(f"DEBUG: Matched BalanceInquiry, config={endpoint_config}, success_count={success_count}")
        elif self.path == "/BIWS/MBTransactions/MessageBroker/Internal_Fund_Transfer":
            endpoint_type = "internal_payment"
            endpoint_config = delay_config.get("internal_payment", {})
            success_count = HostSimulator.internal_payment_success_count
            log(f"DEBUG: Matched Internal_Fund_Transfer, config={endpoint_config}, success_count={success_count}")
        elif self.path == "/BIWS/MBTransactions/MessageBroker/InternalTitleFetch":
            endpoint_type = "internal_title_fetch"
            endpoint_config = delay_config.get("internal_title_fetch", {})
            success_count = HostSimulator.internal_title_fetch_success_count
            log(f"DEBUG: Matched InternalTitleFetch, config={endpoint_config}, success_count={success_count}")

        # Extract config values
        delay_enabled = endpoint_config.get("delay_enabled", False) if endpoint_config else False
        delay_seconds = endpoint_config.get("delay_seconds", 0) if endpoint_config else 0
        delay_after_success_count = endpoint_config.get("delay_after_success_count", 0) if endpoint_config else 0

        log(f"DEBUG: Extracted values - delay_enabled={delay_enabled}, delay_seconds={delay_seconds}, delay_after_success_count={delay_after_success_count}")

        # Determine if delay should be applied (cyclic behavior)
        should_delay = False
        if delay_enabled and delay_after_success_count >= 0:
            if delay_after_success_count == 0:
                should_delay = True
                log(f"DEBUG: delay_after_success_count is 0, setting should_delay=True")
            else:
                cycle_size = delay_after_success_count + 1
                should_delay = success_count % cycle_size == delay_after_success_count
                log(f"DEBUG: cycle_size={cycle_size}, success_count={success_count}, delay_after_success_count={delay_after_success_count}, should_delay calculation: {success_count} % {cycle_size} == {delay_after_success_count} -> {should_delay}")

        # Apply delay before processing
        if should_delay and delay_seconds > 0:
            log(
                f"Applying delay of {delay_seconds} seconds for {endpoint_type}. "
                f"success_count={success_count}, "
                f"delay_after_success_count={delay_after_success_count}"
            )
            time.sleep(delay_seconds)

        # Log delay decision
        if endpoint_type:
            log(
                "DelayDecision: "
                f"endpoint={endpoint_type}, "
                f"config_file={DELAY_CONFIG_FILE}, "
                f"delay_enabled={delay_enabled}, "
                f"delay_seconds={delay_seconds}, "
                f"delay_after_success_count={delay_after_success_count}, "
                f"success_count={success_count}, "
                f"should_delay={should_delay}"
            )

        # -----------------------------
        # Balance Inquiry
        # -----------------------------
        if self.path == "/BIWS/MBTransactions/MessageBroker/BalanceInquiry":

            from_account = request_json.get("fromAccount", "000000")

            log(
                "BalanceInquiry request details: "
                f"fromAccount={from_account}, "
                f"stan={request_json.get('stan', '')}, "
                f"channelId={request_json.get('channelId', '')}, "
                f"processingCode={request_json.get('processingCode', '')}, "
                f"userId={request_json.get('userId', '')}"
            )

            response = {
                "return": {
                    "amount": 10000.00,
                    "branchCode": 1003,
                    "fromAccount": from_account,
                    "CURRENCY_CODE": "PKR"
                },
                "Response_Code": "00",
                "Response_Desc": "SUCCESS"
            }

            HostSimulator.balance_inquiry_success_count += 1

        # -----------------------------
        # Internal Debit Transfer
        # -----------------------------
        elif self.path == "/BIWS/MBTransactions/MessageBroker/Internal_Fund_Transfer":

            log(
                "Internal_Fund_Transfer request details: "
                f"fromAccount={request_json.get('fromAccount', '')}, "
                f"toAccount={request_json.get('toAccount', '')}, "
                f"amount={request_json.get('amount', '')}, "
                f"stan={request_json.get('stan', '')}, "
                f"channelId={request_json.get('channelId', '')}, "
                f"processingCode={request_json.get('processingCode', '')}, "
                f"userId={request_json.get('userId', '')}"
            )

            response = {
                "Response_Code": "00",
                "Response_Desc": "successful"
            }

            HostSimulator.internal_payment_success_count += 1

        # -----------------------------
        # Internal Title Fetch
        # -----------------------------
        elif self.path == "/BIWS/MBTransactions/MessageBroker/InternalTitleFetch":
            transaction_datetime = datetime.now().strftime("%Y-%M-%d %H:%M:%S.%f")[:-3]
            account_number = request_json.get("Account", "")

            if account_number in HostSimulator.account_title_map:
                account_title = HostSimulator.account_title_map[account_number]
                log(
                    "InternalTitleFetch AccountTitle resolved from cache: "
                    f"Account={account_number}, accountTitle={account_title}"
                )
            else:
                account_title = random.choice(HostSimulator.account_title_candidates)
                HostSimulator.account_title_map[account_number] = account_title
                log(
                    "InternalTitleFetch AccountTitle generated: "
                    f"Account={account_number}, accountTitle={account_title}, "
                    f"candidate_count={len(HostSimulator.account_title_candidates)}"
                )

            log(
                "InternalTitleFetch request details: "
                f"agentAccount={request_json.get('agentAccount', '')}, "
                f"channelId={request_json.get('channelId', '')}, "
                f"processingCode={request_json.get('processingCode', '')}, "
                f"stan={request_json.get('stan', '')}, "
                f"userId={request_json.get('userId', '')}"
            )

            response = {
                "return": {
                    "accountTitle": account_title,
                    "agentAccount": request_json.get("agentAccount", ""),
                    "channelId": request_json.get("channelId", ""),
                    "Account": request_json.get("Account", ""),
                    "password": request_json.get("password", ""),
                    "processingCode": request_json.get("processingCode", ""),
                    "stan": request_json.get("stan", ""),
                    "TransactionDateTime": transaction_datetime,
                    "status": "00",
                    "statusDescription": "Sucessfull",
                    "userId": request_json.get("userId", "")
                },
                "Response_Code": "00",
                "Response_Desc": "SUCCESS"
            }

            HostSimulator.internal_title_fetch_success_count += 1

        else:
            self.send_response(404)
            self.end_headers()
            log(f"Unknown endpoint: {self.path}")
            return

        response_json = json.dumps(response)

        self.send_response(200)
        self.send_header("Content-Type", "application/json;charset=utf-8")
        self.end_headers()

        self.wfile.write(response_json.encode())

        log(f"Response: {response}")
        log(f"Balance Inquiry success count: {HostSimulator.balance_inquiry_success_count}")
        log(f"Internal Payment success count: {HostSimulator.internal_payment_success_count}")
        log(f"Internal Title Fetch success count: {HostSimulator.internal_title_fetch_success_count}")
        log("========================================\n")


def run():
    port = 7908
    server = HTTPServer(("0.0.0.0", port), HostSimulator)

    print(f"HOST Simulator running on port {port}")
    log("Simulator Started")

    server.serve_forever()


if __name__ == "__main__":
    run()

