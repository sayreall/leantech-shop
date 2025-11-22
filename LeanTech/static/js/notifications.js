function showNotification(message, type = 'success', duration = 5000) {
    const container = document.getElementById('notificationContainer');
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    
    notification.innerHTML = `
        <span>${message}</span>
        <button class="close-btn" onclick="this.parentElement.remove()">&times;</button>
    `;
    
    container.appendChild(notification);
    
    // Auto remove after duration
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.5s ease-out forwards';
        setTimeout(() => notification.remove(), 500);
    }, duration);
}

function handlePasswordChange(event) {
    event.preventDefault();
    
    const currentPassword = document.getElementById('currentPasswordNew').value;
    const newPassword = document.getElementById('newPasswordNew').value;
    const confirmPassword = document.getElementById('confirmPasswordNew').value;
    
    // Basic validation
    if (!currentPassword || !newPassword || !confirmPassword) {
        showNotification('Please fill in all password fields', 'error');
        return;
    }
    
    if (newPassword !== confirmPassword) {
        showNotification('New passwords do not match', 'error');
        return;
    }

    // Check password strength
    const strengthText = document.querySelector('.password-strength-text').textContent;
    if (strengthText === 'Very Weak' || strengthText === 'Weak') {
        showNotification('Please choose a stronger password', 'warning');
        return;
    }
    
    // Send password change request
    fetch('/change_password', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-Requested-With': 'XMLHttpRequest'  // Add this header
        },
        body: JSON.stringify({
            currentPassword: currentPassword,
            newPassword: newPassword
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Password changed successfully!', 'success');
            // Clear the form
            document.getElementById('passwordChangeForm').reset();
            // Reset strength meter
            document.querySelector('.strength-bar').style.width = '0%';
            document.querySelector('.password-strength-text').textContent = '';
        } else {
            showNotification(data.message || 'Failed to change password', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('An error occurred while changing password', 'error');
    });
}

// Add event listener when document loads
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('passwordChangeForm');
    if (form) {
        form.addEventListener('submit', handlePasswordChange);
    }
}); 