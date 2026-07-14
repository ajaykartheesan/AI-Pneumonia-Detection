const data = JSON.parse(localStorage.getItem("prediction"));

console.log(data);

document.getElementById("prediction").innerHTML =
data.prediction;

document.getElementById("confidence").innerHTML =
data.confidence + "%";

document.getElementById("risk").innerHTML =
data.risk_level;

document.getElementById("recommendation").innerHTML =
data.recommendation;

if(data.gradcam){
    document.getElementById("gradcam").src =
    "http://127.0.0.1:5000" + data.gradcam;
}