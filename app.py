import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import mysql.connector


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != '/health':
            self.send_json(404, {'status': 'not_found'})
            return

        try:
            with mysql.connector.connect(
                host=os.environ['DB_HOST'],
                user=os.environ['MYSQL_USER'],
                password=os.environ['MYSQL_PASSWORD'],
                database=os.environ['MYSQL_DATABASE'],
                connection_timeout=3,
                read_timeout=3,
                write_timeout=3,
                use_pure=True,
            ) as connection:
                with connection.cursor() as cursor:
                    cursor.execute('SELECT DATABASE()')
                    (database,) = cursor.fetchone()
        except mysql.connector.Error as exc:
            self.log_error('MySQL error: %s', exc.errno)
            self.send_json(503, {'status': 'database_unavailable'})
            return

        self.send_json(200, {'status': 'ok', 'database': database})


if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0', 8000), Handler).serve_forever()
