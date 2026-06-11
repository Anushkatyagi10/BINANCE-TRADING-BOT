import http.server
import json
import time
from urllib.parse import parse_qs

class MockBinanceHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Silence default request logging to keep console clean
        pass

    def do_POST(self):
        if self.path.startswith("/fapi/v1/order"):
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8')
            params = parse_qs(post_data)
            
            # Extract query parameters
            # parse_qs returns lists for values
            symbol = params.get('symbol', [''])[0]
            side = params.get('side', [''])[0]
            order_type = params.get('type', [''])[0]
            quantity = params.get('quantity', [''])[0]
            price = params.get('price', ['0'])[0]
            timestamp = params.get('timestamp', [''])[0]
            signature = params.get('signature', [''])[0]
            api_key = self.headers.get('X-MBX-APIKEY', '')

            # Basic verification
            if not api_key:
                self.send_response(401)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"code": -2014, "msg": "API-key format invalid."}).encode('utf-8'))
                return

            if not symbol or not side or not order_type or not quantity or not timestamp or not signature:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"code": -1102, "msg": "Mandatory parameter 'signature' or 'timestamp' was not sent, or was empty."}).encode('utf-8'))
                return

            # Simulate order matching
            order_id = int(time.time() * 1000)
            status = "FILLED" if order_type == "MARKET" else "NEW"
            avg_price = "62500" if order_type == "MARKET" else price

            response_data = {
                "orderId": order_id,
                "symbol": symbol,
                "status": status,
                "clientOrderId": f"mock_{order_id}",
                "price": price,
                "avgPrice": avg_price,
                "origQty": quantity,
                "executedQty": quantity if status == "FILLED" else "0",
                "cumQty": quantity if status == "FILLED" else "0",
                "cumQuote": "0",
                "timeInForce": "GTC",
                "type": order_type,
                "reduceOnly": False,
                "closePosition": False,
                "side": side,
                "positionSide": "BOTH",
                "stopPrice": "0",
                "workingType": "CONTRACT_PRICE",
                "priceProtect": False,
                "origType": order_type,
                "updateTime": order_id
            }

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

def run_server(port=8080):
    server_address = ('', port)
    httpd = http.server.HTTPServer(server_address, MockBinanceHandler)
    print(f"Mock Binance Futures Testnet Server running on port {port}...")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Mock Server...")
        httpd.server_close()

if __name__ == "__main__":
    run_server()
