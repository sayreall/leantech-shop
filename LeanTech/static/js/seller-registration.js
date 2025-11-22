document.addEventListener('DOMContentLoaded', function() {
    let isOtpVerified = false;
    let sellerEmail = '';

    function setLoading(button, isLoading) {
        button.disabled = isLoading;
        button.innerHTML = isLoading ? '<i class="fas fa-spinner fa-spin"></i> Processing...' : button.getAttribute('data-original-text');
    }

    function isValidEmail(email) {
        return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    }

    function nextStep(currentStep) {
        document.querySelector('.progress__item--active').classList.remove('progress__item--active');
        document.querySelectorAll('.progress__item')[currentStep].classList.add('progress__item--active');
        document.querySelector('.progress__line').style.width = `${currentStep * 25}%`;
        document.querySelectorAll('.form__content').forEach(content => content.classList.add('form__content--hidden'));
        document.getElementById(`step${currentStep + 1}`).classList.remove('form__content--hidden');
    }

    function handleFetch(url, method, body) {
        return fetch(url, {
            method,
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        }).then(response => response.json());
    }

    function validateFields(fields) {
        for (const { selector, message } of fields) {
            const element = document.querySelector(selector);
            if (!element.value.trim()) {
                alert(message);
                element.focus();
                return false;
            }
        }
        return true;
    }

    function handleOtpInput(otpInputs) {
        otpInputs.forEach((input, index) => {
            input.addEventListener('input', () => {
                if (input.value && index < otpInputs.length - 1) otpInputs[index + 1].focus();
            });
            input.addEventListener('keydown', (e) => {
                if (e.key === 'Backspace' && !input.value && index > 0) otpInputs[index - 1].focus();
            });
        });
    }

    function handleFileUpload(fileInput, uploadText) {
        fileInput.addEventListener('change', (e) => {
            const fileName = e.target.files[0]?.name;
            if (fileName) uploadText.textContent = fileName;
        });
    }

    function resetForm() {
        document.querySelectorAll('.form__content').forEach(content => content.classList.add('form__content--hidden'));
        document.getElementById('step1').classList.remove('form__content--hidden');
        document.querySelectorAll('.progress__item').forEach(item => item.classList.remove('progress__item--active'));
        document.querySelectorAll('.progress__item')[0].classList.add('progress__item--active');
        document.querySelector('.progress__line').style.width = '0%';
        document.querySelectorAll('input').forEach(input => input.value = '');
        document.querySelectorAll('select').forEach(select => select.selectedIndex = 0);
        document.querySelector('.upload-box__text').textContent = 'Upload Image';
    }

    const sendOtpBtn = document.getElementById('sendOtpBtn');
    sendOtpBtn.setAttribute('data-original-text', sendOtpBtn.innerHTML);
    sendOtpBtn.addEventListener('click', function() {
        const emailInput = document.getElementById('email');
        sellerEmail = emailInput.value.trim();
        if (!sellerEmail || !isValidEmail(sellerEmail)) {
            alert('Please enter a valid email address');
            return;
        }
        setLoading(sendOtpBtn, true);
        handleFetch('/my-account/become-a-seller', 'POST', { action: 'send_otp', email: sellerEmail })
            .then(data => {
                if (data.success) {
                    nextStep(1);
                    alert('OTP sent successfully');
                } else {
                    alert(data.message || 'Failed to send OTP');
                }
            })
            .catch(() => alert('Failed to send OTP. Please try again.'))
            .finally(() => setLoading(sendOtpBtn, false));
    });

    const verifyOtpBtn = document.getElementById('verifyOtpBtn');
    verifyOtpBtn.setAttribute('data-original-text', verifyOtpBtn.innerHTML);
    verifyOtpBtn.addEventListener('click', function() {
        const otp = Array.from(document.querySelectorAll('.otp__input')).map(input => input.value).join('');
        if (otp.length !== 6) return alert('Please enter a valid 6-digit OTP ');
        setLoading(verifyOtpBtn, true);
        handleFetch('/my-account/become-a-seller', 'POST', { action: 'verify_otp', email: sellerEmail, otp })
            .then(data => {
                if (data.success) {
                    isOtpVerified = true;
                    nextStep(2);
                    alert('OTP verified successfully');
                } else {
                    alert(data.message || 'Invalid OTP');
                    document.querySelectorAll('.otp__input').forEach(input => input.value = '');
                    document.querySelector('.otp__input').focus();
                }
            })
            .catch(() => alert('Failed to verify OTP. Please try again.'))
            .finally(() => setLoading(verifyOtpBtn, false));
    });

    const step3Form = document.getElementById('step3-form');
    step3Form.addEventListener('submit', function(e) {
        e.preventDefault();
        const requiredFields = [
            { selector: 'input[placeholder="Enter your first name"]', message: 'Please enter your first name' },
            { selector: 'input[placeholder="Enter your last name"]', message: 'Please enter your last name' },
            { selector: 'input[placeholder="Phone No."]', message: 'Please enter your phone number' },
            { selector: '#seller-province', message: 'Please select a province' },
            { selector: '#seller-city', message: 'Please select a city' },
            { selector: 'input[placeholder="Enter Postcode"]', message: 'Please enter postcode' },
            { selector: '#seller-barangay', message: 'Please select a barangay' },
            { selector: 'input[placeholder="Enter Street Address"]', message: 'Please enter street address' }
        ];
        if (validateFields(requiredFields)) nextStep(3);
    });

    const submitBtn = document.querySelector('.btn--submit');
    submitBtn.setAttribute('data-original-text', submitBtn.innerHTML);
    submitBtn.addEventListener('click', function(e) {
        e.preventDefault();
        const requiredFields = [
            { selector: 'input[placeholder="Enter your shop name"]', label: 'Shop Name' },
            { selector: '#password', label: 'Password' },
            { selector: '#confirmPassword', label: 'Confirm Password' }
        ];
        if (!validateFields(requiredFields)) return;

        const password = document.getElementById('password').value;
        const confirmPassword = document.getElementById('confirmPassword').value;
        const termsCheckbox = document.getElementById('terms');


        
        if (password !== confirmPassword) return alert('Passwords do not match');
        if (!termsCheckbox.checked) return alert('Please agree to the terms and conditions');

        setLoading(submitBtn, true);
        const registrationData = {
            email: sellerEmail,
            otp: Array.from(document.querySelectorAll('.otp__input')).map(input => input.value).join(''),
            first_name: document.querySelector('input[placeholder="Enter your first name"]').value.trim(),
            last_name: document.querySelector('input[placeholder="Enter your last name"]').value.trim(),
            phone: document.querySelector('input[placeholder="Phone No."]').value.trim(),
            address: {
                province: document.querySelector('#seller-province').value,
                city: document.querySelector('#seller-city').value,
                postcode: document.querySelector('input[placeholder="Enter Postcode"]').value.trim(),
                barangay: document.querySelector('#seller-barangay').value,
                street: document.querySelector('input[placeholder="Enter Street Address"]').value.trim()
            },
            shop_name: document.querySelector('input[placeholder="Enter your shop name"]').value.trim(),
            password: document.getElementById('password').value,
            logo: null
        };

        const fileInput = document.getElementById('file-upload');
        if (fileInput.files.length > 0) {
            const reader = new FileReader();
            reader.onload = function(e) {
                registrationData.logo = e.target.result;
                sendRegistrationData(registrationData);
            };
            reader.readAsDataURL(fileInput.files[0]);
        } else {
            sendRegistrationData(registrationData);
        }
    });

    function sendRegistrationData(data) {
        handleFetch('/my-account/become-a-seller', 'POST', { action: 'register_seller', ...data })
            .then(data => {
                if (data.success) {
                    nextStep(4);
                    alert('Seller registered successfully');
                } else {
                    alert(data.message || 'Registration failed');
                }
            })
            .catch(() => alert('Failed to register. Please try again.'))
            .finally(() => setLoading(submitBtn, false));
    }

    const otpInputs = document.querySelectorAll('.otp__input');
    handleOtpInput(otpInputs);

    const fileInput = document.getElementById('file-upload');
    const uploadText = document.querySelector('.upload-box__text');
    handleFileUpload(fileInput, uploadText);

    const resetButton = document.getElementById('resetButton');
    if (resetButton) {
        resetButton.addEventListener('click', resetForm);
    }

    function checkActiveTab() {
        const activeTabContent = document.querySelector('.tab-content.active');
        if (activeTabContent && activeTabContent.id === 'become-seller') {
            checkSellerStatus();
        }
    }

    checkActiveTab();

    const tabLinks = document.querySelectorAll('.tab-link');
    tabLinks.forEach(link => {
        link.addEventListener('click', () => setTimeout(checkActiveTab, 50));
    });

    function checkSellerStatus() {
        fetch('/my-account/become-a-seller', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ action: 'check_seller_status' })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const step5 = document.getElementById('step5');
                document.querySelectorAll('#step1, #step2, #step3, #step4').forEach(step => step.classList.add('form__content--hidden'));
                step5.classList.remove('form__content--hidden');
                document.querySelector('.progress__line').style.width = '100%';
                const mainTitle = step5.querySelector('.main-title');
                const subTitle = step5.querySelector('.sub-title');
                const approvalMessage = step5.querySelector('.approval-message');
                const notificationMessage = step5.querySelector('.notification-message');
                const actionButton = step5.querySelector('.action-button');

                switch(data.status) {
                    case 'Pending':
                        approvalMessage.textContent = 'Seller Registration Pending';
                        notificationMessage.textContent = 'Your seller registration is currently under review.';
                        actionButton.textContent = 'OK';
                        actionButton.onclick = resetForm;
                        break;
                    case 'Approved':
                        approvalMessage.textContent = 'Seller Registration Approved!';
                        notificationMessage.textContent = 'You now have access to your seller dashboard.';
                        actionButton.textContent = 'Open Seller Dashboard';
                        actionButton.onclick = () => openSellerDashboard(data.shop_name);
                        break;
                    case 'Rejected':
                        approvalMessage.textContent = 'Seller Registration Rejected';
                        notificationMessage.textContent = 'Your seller registration has been declined.';
                        actionButton.textContent = 'Reapply';
                        actionButton.onclick = resetForm;
                        break;
                }
            } else {
                resetForm();
            }
        })
        .catch(error => console.error('Error checking seller status:', error));
    }

    function openSellerDashboard(shopName) {
        const password = prompt('Enter your seller account password:');
        if (password) {
            handleFetch('/my-account/become-a-seller', 'POST', { action: 'verify_seller_password', password })
                .then(data => {
                    if (data.success) {
                        // Use the formatted shop name for the URL
                        const formattedShopName = data.shop_name.replace(/\s+/g, '-').toLowerCase();
                        window.open(`/seller/${formattedShopName}`, '_blank');
                    } else {
                        alert(data.message);
                    }
                })
                .catch(error => console.error('Error verifying seller password:', error));
        }
    }

    checkActiveTab();
});