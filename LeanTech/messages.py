from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from .models import get_db_connection
from datetime import datetime

messages = Blueprint('messages', __name__)

@messages.route('/api/send_message', methods=['POST'])
@login_required
def send_message():
    try:
        data = request.json
        receiver_id = data.get('receiver_id')
        content = data.get('content')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO messages (sender_id, receiver_id, content)
            VALUES (%s, %s, %s)
        """, (current_user.id, receiver_id, content))
        
        conn.commit()
        message_id = cursor.lastrowid
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message_id': message_id,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@messages.route('/api/get_conversations', methods=['GET'])
@login_required
def get_conversations():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get list of conversations with latest message
        cursor.execute("""
            SELECT 
                DISTINCT c.id,
                c.username,
                s.shop_name,
                m.content as last_message,
                m.timestamp as last_message_time,
                (SELECT COUNT(*) 
                 FROM messages 
                 WHERE sender_id = c.id 
                 AND receiver_id = %s 
                 AND is_read = FALSE) as unread_count
            FROM messages m
            JOIN customer c ON (c.id = m.sender_id OR c.id = m.receiver_id)
            LEFT JOIN seller s ON s.customer_id = c.id
            WHERE 
                (m.sender_id = %s OR m.receiver_id = %s)
                AND c.id != %s
                AND m.timestamp = (
                    SELECT MAX(timestamp)
                    FROM messages
                    WHERE (sender_id IN (%s, c.id) AND receiver_id IN (%s, c.id))
                )
            ORDER BY m.timestamp DESC
        """, (current_user.id,) * 6)
        
        conversations = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({'success': True, 'conversations': conversations})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@messages.route('/api/get_messages/<int:other_user_id>', methods=['GET'])
@login_required
def get_messages(other_user_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get messages between current user and other user
        cursor.execute("""
            SELECT m.*, 
                s.username as sender_username,
                r.username as receiver_username
            FROM messages m
            JOIN customer s ON m.sender_id = s.id
            JOIN customer r ON m.receiver_id = r.id
            WHERE (m.sender_id = %s AND m.receiver_id = %s)
                OR (m.sender_id = %s AND m.receiver_id = %s)
            ORDER BY m.timestamp ASC
        """, (current_user.id, other_user_id, other_user_id, current_user.id))
        
        messages = cursor.fetchall()
        
        # Mark messages as read
        cursor.execute("""
            UPDATE messages 
            SET is_read = TRUE
            WHERE sender_id = %s AND receiver_id = %s AND is_read = FALSE
        """, (other_user_id, current_user.id))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'success': True, 'messages': messages})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})