document.addEventListener('DOMContentLoaded', function() {
    const passwordInput = document.getElementById('password');
    const confirmPasswordInput = document.getElementById('confirmPassword');
    const strengthBar = document.querySelector('.strength-bar__fill');
    const strengthText = document.querySelector('.strength-text');
    const requirements = document.querySelectorAll('.requirement');
    const matchMessage = document.querySelector('.password-match-message');
    const toggleButtons = document.querySelectorAll('.password-toggle');

    const strengthLevels = {
        0: { text: '', color: 'transparent' },
        1: { text: 'Weak', color: '#e74c3c' },
        2: { text: 'Medium', color: '#f1c40f' },
        3: { text: 'Strong', color: '#2ecc71' }
    };

    function checkPasswordStrength(password) {
        let strength = 0;
        const checks = {
            length: password.length >= 8,
            uppercase: /[A-Z]/.test(password),
            lowercase: /[a-z]/.test(password),
            number: /[0-9]/.test(password),
            special: /[^A-Za-z0-9]/.test(password)
        };

        // Update requirement indicators
        requirements.forEach(req => {
            const type = req.dataset.requirement;
            if (checks[type]) {
                req.classList.add('valid');
            } else {
                req.classList.remove('valid');
            }
        });

        // Calculate strength
        strength = Object.values(checks).filter(Boolean).length;

        // Update strength indicator
        strengthBar.style.width = `${(strength / 5) * 100}%`;
        strengthBar.style.backgroundColor = strengthLevels[strength].color;
        strengthText.textContent = strengthLevels[strength].text;
    }

    function checkPasswordMatch() {
        if (confirmPasswordInput.value === '') {
            matchMessage.textContent = '';
            matchMessage.style.color = '';
        } else if (passwordInput.value === confirmPasswordInput.value) {
            matchMessage.textContent = 'Passwords match';
            matchMessage.style.color = '#2ecc71';
        } else {
            matchMessage.textContent = 'Passwords do not match';
            matchMessage.style.color = '#e74c3c';
        }
    }

    // Toggle password visibility
    toggleButtons.forEach(button => {
        button.addEventListener('click', function() {
            const input = this.previousElementSibling;
            const icon = this.querySelector('i');
            
            if (input.type === 'password') {
                input.type = 'text';
                icon.classList.remove('fa-eye');
                icon.classList.add('fa-eye-slash');
            } else {
                input.type = 'password';
                icon.classList.remove('fa-eye-slash');
                icon.classList.add('fa-eye');
            }
        });
    });

    // Event listeners
    passwordInput.addEventListener('input', function() {
        checkPasswordStrength(this.value);
        checkPasswordMatch();
    });

    confirmPasswordInput.addEventListener('input', checkPasswordMatch);
}); 