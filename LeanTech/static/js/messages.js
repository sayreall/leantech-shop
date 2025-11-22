document.addEventListener('DOMContentLoaded', function() {
    const messagesToggle = document.getElementById('messages-toggle');
    const messagesPopup = document.getElementById('messages-popup');
    const messagesList = document.querySelector('.message-list');
    const chatMessages = document.querySelector('.chat-messages');
    const defaultMessage = document.getElementById('default-message');
    const messagesHistory = document.querySelector('.messages-history');
    const messageInput = document.querySelector('.message-input');
    const sendButton = document.querySelector('.send-button');
    const closeMessages = document.querySelector('.close-messages');
    let currentChatUserId = null;

    // Toggle messages popup
    if (messagesToggle && messagesPopup) {
        messagesToggle.addEventListener('click', () => {
            messagesPopup.style.display = messagesPopup.style.display === 'none' ? 'flex' : 'none';
            if (messagesPopup.style.display === 'flex') {
                loadUsers();
            }
        });

        closeMessages.addEventListener('click', () => {
            messagesPopup.style.display = 'none';
        });

        // Close on click outside
        document.addEventListener('click', (e) => {
            if (!messagesPopup.contains(e.target) && !messagesToggle.contains(e.target)) {
                messagesPopup.style.display = 'none';
            }
        });
    }

    // Load users
    function loadUsers() {
        fetch('/get_chat_users')
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    messagesList.innerHTML = '';
                    data.users.forEach(user => {
                        const messageItem = document.createElement('div');
                        messageItem.className = 'message-item';
                        messageItem.setAttribute('data-user-id', user.id);
                        
                        messageItem.innerHTML = `
                            <img src="/static/img/default-avatar.png" alt="${user.display_name}" class="avatar">
                            <div class="message-details">
                                <div class="sender">${user.display_name}</div>
                                <div class="preview">${user.user_type}</div>
                            </div>
                        `;
                        
                        messageItem.addEventListener('click', () => openChat(user));
                        messagesList.appendChild(messageItem);
                    });
                }
            })
            .catch(error => console.error('Error loading users:', error));
    }

    // Open chat with user
    function openChat(user) {
        currentChatUserId = user.id;
        defaultMessage.style.display = 'none';
        chatMessages.style.display = 'flex';
        document.querySelector('.chat-user-name').textContent = user.display_name;
        loadMessages(user.id);
    }

    // Load messages
    function loadMessages(userId) {
        fetch(`/get_messages/${userId}`)
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    messagesHistory.innerHTML = '';
                    data.messages.forEach(msg => {
                        const messageEl = document.createElement('div');
                        messageEl.className = `message-bubble ${msg.sender_id == currentUser.id ? 'message-sent' : 'message-received'}`;
                        messageEl.innerHTML = `
                            ${msg.content}
                            <div class="message-time">${new Date(msg.timestamp).toLocaleTimeString()}</div>
                        `;
                        messagesHistory.appendChild(messageEl);
                    });
                    messagesHistory.scrollTop = messagesHistory.scrollHeight;
                }
            });
    }

    // Send message
    function sendMessage() {
        const content = messageInput.value.trim();
        if (content && currentChatUserId) {
            fetch('/send_message', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    receiver_id: currentChatUserId,
                    message: content
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    messageInput.value = '';
                    loadMessages(currentChatUserId);
                }
            });
        }
    }

    // Event listeners
    sendButton.addEventListener('click', sendMessage);
    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });

    // Load users when opening messages
    document.getElementById('messages-button').addEventListener('click', function() {
        document.getElementById('messages-popup').classList.toggle('active');
        loadUsers();
    });
    
});
