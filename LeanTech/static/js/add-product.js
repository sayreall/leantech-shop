let specCount = 1;
const MAX_SPECS = 10;

function addSpecField() {
    if (specCount >= MAX_SPECS) {
        alert("You can add a maximum of 10 specifications.");
        return;
    }

    const container = document.getElementById('form-group');
    const specDiv = document.createElement('div');
    specDiv.className = 'spec-field';
    specDiv.innerHTML = `
        <input type="text" name="spec_key_${specCount}" placeholder="Specification Name: e.g., Brand: Battery:" required>
        <input type="text" name="spec_value_${specCount}" placeholder="Specification Value: Lenovo, 5000mAh" required>
        <button type="button" onclick="removeSpecField(this)">Remove</button>
    `;
    container.appendChild(specDiv);
    specCount++;

    updateAddButton();
}

function removeSpecField(button) {
    button.parentElement.remove();
    specCount--;
    updateAddButton();
}

function updateAddButton() {
    const addButton = document.getElementById('add-spec-btn');
    addButton.disabled = specCount >= MAX_SPECS;
}

function showDetails() {
    document.getElementById('page1').classList.add('hidden');
    document.getElementById('page2').classList.remove('hidden');
}

function showPage1() {
    document.getElementById('page2').classList.add('hidden');
    document.getElementById('page1').classList.remove('hidden');
}

    document.getElementById('addProductForm').onsubmit = function() {
        document.getElementById('submitBtn').disabled = true;
    };
