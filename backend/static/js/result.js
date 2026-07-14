const data = JSON.parse(localStorage.getItem("prediction"));

if(data){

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
        data.gradcam;

    }

document.querySelector(".btn-primary").onclick = function(){

    const data = JSON.parse(localStorage.getItem("prediction"));

    const url =

    "/download_report?"

    + "name=" + encodeURIComponent(data.name)

    + "&age=" + encodeURIComponent(data.age)

    + "&gender=" + encodeURIComponent(data.gender)

    + "&prediction=" + encodeURIComponent(data.prediction)

    + "&confidence=" + encodeURIComponent(data.confidence)

    + "&risk=" + encodeURIComponent(data.risk)

    + "&recommendation=" + encodeURIComponent(data.recommendation);

    window.open(url);

}
}