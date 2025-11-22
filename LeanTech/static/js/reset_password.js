document.addEventListener('DOMContentLoaded', function() {
    const newPassword = document.getElementById('new_password');
    const confirmPassword = document.getElementById('confirm_password');
    const strengthBarFill = document.querySelector('.strength-bar-fill');
    const strengthText = document.querySelector('.strength-text');
    const passwordMatch = document.querySelector('.password-match');
    const toggleButtons = document.querySelectorAll('.password-toggle');

    // Toggle password visibility
    toggleButtons.forEach(button => {
        button.addEventListener('click', function() {
            const input = this.previousElementSibling;
            if (input.type === 'password') {
                input.type = 'text';
                this.classList.remove('fa-eye-slash');
                this.classList.add('fa-eye');
            } else {
                input.type = 'password';
                this.classList.remove('fa-eye');
                this.classList.add('fa-eye-slash');
            }
        });
    });

    // Check password strength
    function checkPasswordStrength(password) {
        let strength = 0;
        
        // Add strength for length
        if (password.length >= 8) strength++;
        
        // Add strength for character types
        if (password.match(/[a-z]/)) strength++;
        if (password.match(/[A-Z]/)) strength++;
        if (password.match(/\d/)) strength++;
        if (password.match(/[^a-zA-Z\d]/)) strength++;

        // Update strength bar and text
        strengthBarFill.style.width = '0';
        strengthText.textContent = '';
        
        if (password.length > 0) {
            const percentage = (strength / 5) * 100;
            strengthBarFill.style.width = percentage + '%';

            if (strength <= 2) {
                strengthBarFill.style.backgroundColor = '#e74c3c';
                strengthText.textContent = 'Weak';
                strengthText.style.color = '#e74c3c';
            } else if (strength <= 3) {
                strengthBarFill.style.backgroundColor = '#f1c40f';
                strengthText.textContent = 'Medium';
                strengthText.style.color = '#f1c40f';
            } else {
                strengthBarFill.style.backgroundColor = '#2ecc71';
                strengthText.textContent = 'Strong';
                strengthText.style.color = '#2ecc71';
            }
        }
    }

    // Check password match
    function checkPasswordMatch() {
        if (confirmPassword.value === '') {
            passwordMatch.textContent = '';
        } else if (newPassword.value === confirmPassword.value) {
            passwordMatch.textContent = 'Passwords match';
            passwordMatch.style.color = '#2ecc71';
        } else {
            passwordMatch.textContent = 'Passwords do not match';
            passwordMatch.style.color = '#e74c3c';
        }
    }

    // Event listeners
    newPassword.addEventListener('input', function() {
        checkPasswordStrength(this.value);
        if (confirmPassword.value) {
            checkPasswordMatch();
        }
    });

    confirmPassword.addEventListener('input', checkPasswordMatch);
}); 