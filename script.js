let display = document.getElementById("display");
function insert(value) {
    if (["sin", "cos", "tan", "asin", "acos", "atan", "log", "ln", "sqrt"].includes(value)) {
        display.value += value + "("; // auto-add '(' after trig/log functions
    } else if (value === "nCr") {
        display.value += "nCr("; // format like nCr(5,2)
    } else if (value === "nPr") {
        display.value += "nPr("; // format like nPr(5,2)
    } else if (value === "x!") {
        display.value += "!"; // factorial
    } else if (value === "π") {
        display.value += "π"; // pi constant
    } else if (value === "e") {
        display.value += "e"; // e constant
    } else {
        display.value += value;
    }
}


function clearAll() {
    display.value = "";
}

function backspace() {
    display.value = display.value.slice(0, -1);
}

function calculate() {
    fetch("/calculate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ expression: display.value })
    })
    .then(response => response.json())
    .then(data => display.value = data.result)
    .catch(err => display.value = "Error");
}
