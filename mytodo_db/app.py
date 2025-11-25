from flask import Flask, request, jsonify, render_template
import pymysql
from werkzeug.security import generate_password_hash, check_password_hash
import uuid
import functools

app = Flask(__name__)

# 데이터베이스 설정
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'test1234',
    'db': 'mytodo',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor
}

def get_db_connection():
    return pymysql.connect(**DB_CONFIG)

def init_db():
    """데이터베이스 초기화: 기존 테이블 삭제 후 재생성 (스키마 변경 적용을 위해)"""
    conn = pymysql.connect(host='localhost', user='root', password='your_password', charset='utf8mb4')
    try:
        with conn.cursor() as cursor:
            cursor.execute("CREATE DATABASE IF NOT EXISTS mytodo")
            cursor.execute("USE mytodo")
            
            # 테이블 존재 여부 확인 및 필요한 경우에만 재생성하도록 로직을 개선할 수도 있으나,
            # 현재 요구사항(스키마 변경 확실한 적용)을 위해 DROP 후 CREATE 유지.
            # 데이터 보존이 필요하다면 ALTER TABLE을 사용해야 하지만, 개발 단계이므로 초기화.
            cursor.execute("DROP TABLE IF EXISTS Todos")
            cursor.execute("DROP TABLE IF EXISTS Users")
            
            # Users 테이블 생성
            cursor.execute("""
                CREATE TABLE Users (
                    user_id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) NOT NULL UNIQUE,
                    password_hash VARCHAR(255) NOT NULL,
                    api_token VARCHAR(100) DEFAULT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Todos 테이블 생성 (order_index 추가됨)
            cursor.execute("""
                CREATE TABLE Todos (
                    todo_id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    content TEXT NOT NULL,
                    is_completed BOOLEAN DEFAULT FALSE,
                    order_index INT NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
                )
            """)
        conn.commit()
        print("데이터베이스 초기화 완료 (테이블 재생성됨)")
    except Exception as e:
        print(f"데이터베이스 초기화 오류: {e}")
    finally:
        conn.close()

# 인증 데코레이터
def require_api_token(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': '인증 토큰이 필요합니다.'}), 401
        
        token = auth_header.split(" ")[1]
        
        conn = get_db_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("SELECT user_id FROM Users WHERE api_token = %s", (token,))
                user = cursor.fetchone()
                if not user:
                    return jsonify({'error': '유효하지 않은 토큰입니다.'}), 401
                request.user_id = user['user_id']
        finally:
            conn.close()
            
        return f(*args, **kwargs)
    return decorated_function

# 라우트

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': '아이디와 비밀번호를 입력해주세요.'}), 400

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT user_id FROM Users WHERE username = %s", (username,))
            if cursor.fetchone():
                return jsonify({'error': '이미 존재하는 아이디입니다.'}), 409
            
            password_hash = generate_password_hash(password)
            cursor.execute("INSERT INTO Users (username, password_hash) VALUES (%s, %s)", (username, password_hash))
            conn.commit()
            
        return jsonify({'message': '회원가입이 완료되었습니다.'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT user_id, password_hash FROM Users WHERE username = %s", (username,))
            user = cursor.fetchone()
            
            if user and check_password_hash(user['password_hash'], password):
                new_token = str(uuid.uuid4())
                cursor.execute("UPDATE Users SET api_token = %s WHERE user_id = %s", (new_token, user['user_id']))
                conn.commit()
                return jsonify({'message': '로그인 성공', 'token': new_token, 'username': username}), 200
            else:
                return jsonify({'error': '아이디 또는 비밀번호가 올바르지 않습니다.'}), 401
    finally:
        conn.close()

@app.route('/logout', methods=['POST'])
@require_api_token
def logout():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("UPDATE Users SET api_token = NULL WHERE user_id = %s", (request.user_id,))
            conn.commit()
        return jsonify({'message': '로그아웃 되었습니다.'}), 200
    finally:
        conn.close()

@app.route('/users/me', methods=['PUT'])
@require_api_token
def update_user():
    data = request.json
    new_password = data.get('password')
    
    if not new_password:
        return jsonify({'error': '새 비밀번호를 입력해주세요.'}), 400
        
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            password_hash = generate_password_hash(new_password)
            cursor.execute("UPDATE Users SET password_hash = %s WHERE user_id = %s", (password_hash, request.user_id))
            conn.commit()
        return jsonify({'message': '정보가 수정되었습니다.'}), 200
    finally:
        conn.close()

@app.route('/users/me', methods=['DELETE'])
@require_api_token
def delete_user():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM Users WHERE user_id = %s", (request.user_id,))
            conn.commit()
        return jsonify({'message': '회원 탈퇴가 완료되었습니다.'}), 200
    finally:
        conn.close()

@app.route('/todos', methods=['GET'])
@require_api_token
def get_todos():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # order_index 기준 오름차순 정렬
            cursor.execute("SELECT * FROM Todos WHERE user_id = %s ORDER BY order_index ASC, created_at DESC", (request.user_id,))
            todos = cursor.fetchall()
        return jsonify(todos), 200
    finally:
        conn.close()

@app.route('/todos', methods=['POST'])
@require_api_token
def create_todo():
    data = request.json
    content = data.get('content')
    
    if not content:
        return jsonify({'error': '내용을 입력해주세요.'}), 400
    
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # 현재 최대 order_index 조회하여 다음 순서 결정
            cursor.execute("SELECT COALESCE(MAX(order_index), 0) as max_idx FROM Todos WHERE user_id = %s", (request.user_id,))
            result = cursor.fetchone()
            next_order = result['max_idx'] + 1 if result else 1

            cursor.execute("INSERT INTO Todos (user_id, content, order_index) VALUES (%s, %s, %s)", (request.user_id, content, next_order))
            conn.commit()
            todo_id = cursor.lastrowid
            
            cursor.execute("SELECT * FROM Todos WHERE todo_id = %s", (todo_id,))
            new_todo = cursor.fetchone()
            
        return jsonify(new_todo), 201
    finally:
        conn.close()

@app.route('/todos/reorder', methods=['PUT'])
@require_api_token
def reorder_todos():
    data = request.json
    order_list = data.get('order') # [id1, id2, id3, ...]
    
    if not order_list:
        return jsonify({'error': '순서 데이터가 없습니다.'}), 400
        
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            for index, todo_id in enumerate(order_list):
                cursor.execute("UPDATE Todos SET order_index = %s WHERE todo_id = %s AND user_id = %s", (index, todo_id, request.user_id))
            conn.commit()
        return jsonify({'message': '순서가 저장되었습니다.'}), 200
    finally:
        conn.close()

@app.route('/todos/<int:todo_id>', methods=['PUT'])
@require_api_token
def update_todo(todo_id):
    data = request.json
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # 본인 확인
            cursor.execute("SELECT user_id FROM Todos WHERE todo_id = %s", (todo_id,))
            todo = cursor.fetchone()
            if not todo or todo['user_id'] != request.user_id:
                return jsonify({'error': '권한이 없거나 존재하지 않는 항목입니다.'}), 404

            updates = []
            params = []
            
            if 'content' in data:
                updates.append("content = %s")
                params.append(data['content'])
            if 'is_completed' in data:
                updates.append("is_completed = %s")
                params.append(data['is_completed'])
            
            if updates:
                params.append(todo_id)
                query = f"UPDATE Todos SET {', '.join(updates)} WHERE todo_id = %s"
                cursor.execute(query, tuple(params))
                conn.commit()
            
            cursor.execute("SELECT * FROM Todos WHERE todo_id = %s", (todo_id,))
            updated_todo = cursor.fetchone()
            return jsonify(updated_todo), 200
    finally:
        conn.close()

@app.route('/todos/<int:todo_id>', methods=['DELETE'])
@require_api_token
def delete_todo(todo_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            # 본인 확인 및 삭제
            cursor.execute("SELECT user_id FROM Todos WHERE todo_id = %s", (todo_id,))
            todo = cursor.fetchone()
            if not todo or todo['user_id'] != request.user_id:
                return jsonify({'error': '권한이 없거나 존재하지 않는 항목입니다.'}), 404
                
            cursor.execute("DELETE FROM Todos WHERE todo_id = %s", (todo_id,))
            conn.commit()
            return jsonify({'message': '삭제되었습니다.'}), 200
    finally:
        conn.close()

if __name__ == '__main__':
    init_db()  # 서버 시작 시 DB 초기화 (테이블 재생성)
    app.run(debug=True, port=5000)
