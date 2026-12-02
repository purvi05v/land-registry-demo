// ============================================================
// LAND REGISTRY SECURITY DEMO
// ============================================================


let currentSystem = false;


// ============================================================
// API HELPER
// ============================================================

async function api(url, options = {}) {

    const response = await fetch(url, options);

    let data;

    try {

        data = await response.json();

    } catch (error) {

        throw new Error(
            "Server returned an invalid response."
        );

    }

    if (!response.ok) {

        throw new Error(
            data.message || "Request failed."
        );

    }

    return data;
}


// ============================================================
// UPDATE SYSTEM UI
// ============================================================

function setSystemUI(enabled) {

    currentSystem = enabled;


    const status =
        document.getElementById("systemStatus");

    const dot =
        document.getElementById("statusDot");

    const tag =
        document.getElementById("securityTag");

    const enableButton =
        document.getElementById("enableButton");


    const pinning =
        document.getElementById("pinningStatus");

    const replay =
        document.getElementById("replayStatus");

    const multisig =
        document.getElementById("multisigStatus");

    const hash =
        document.getElementById("hashStatus");


    const workflowCheck =
        document.getElementById("workflowCheck");

    const workflowDescription =
        document.getElementById("workflowDescription");

    const workflowDecision =
        document.getElementById("workflowDecision");


    // ========================================================
    // PROPOSED SYSTEM ON
    // ========================================================

    if (enabled) {

        status.textContent =
            "Proposed Security ACTIVE";

        status.className =
            "secure-status";


        dot.className =
            "status-dot active";


        tag.textContent =
            "ENABLED";

        tag.className =
            "tag success-tag";


        enableButton.textContent =
            "Proposed Security Enabled";

        enableButton.disabled = true;


        setControl(pinning, true);

        setControl(replay, true);

        setControl(multisig, true);

        setControl(hash, true);


        workflowCheck.textContent =
            "Security controls verify the request";


        workflowDescription.textContent =
            "Certificate, nonce, authorization and record integrity are checked.";


        workflowDecision.textContent =
            "Suspicious requests are detected and blocked.";

    }


    // ========================================================
    // PROPOSED SYSTEM OFF
    // ========================================================

    else {

        status.textContent =
            "Current System";

        status.className =
            "";


        dot.className =
            "status-dot";


        tag.textContent =
            "DISABLED";

        tag.className =
            "tag warning-tag";


        enableButton.textContent =
            "Enable Proposed Security";

        enableButton.disabled = false;


        setControl(pinning, false);

        setControl(replay, false);

        setControl(multisig, false);

        setControl(hash, false);


        workflowCheck.textContent =
            "No additional security controls";


        workflowDescription.textContent =
            "Current workflow processes the request normally.";


        workflowDecision.textContent =
            "An attack can reach the registry in this demonstration.";

    }

}


// ============================================================
// CONTROL STATUS
// ============================================================

function setControl(element, enabled) {

    element.textContent =
        enabled ? "ON" : "OFF";

    element.className =
        enabled
            ? "control-on"
            : "control-off";
}


// ============================================================
// SECURITY MESSAGE
// ============================================================

function showSecurityMessage(
    message,
    type = "info"
) {

    const box =
        document.getElementById(
            "securityMessage"
        );

    box.textContent = message;

    box.className =
        `message ${type}`;
}


// ============================================================
// LOAD STATUS
// ============================================================

async function loadStatus() {

    try {

        const data =
            await api("/status");

        setSystemUI(
            data.proposed_system
        );

        updateLandRecord(
            data.land_record
        );

    } catch (error) {

        console.error(error);

    }

}


// ============================================================
// UPDATE LAND RECORD
// ============================================================

function updateLandRecord(record) {

    if (!record) {
        return;
    }


    document.getElementById(
        "plotId"
    ).textContent =
        record.plot_id;


    document.getElementById(
        "district"
    ).textContent =
        record.district;


    document.getElementById(
        "owner"
    ).textContent =
        record.owner;


    document.getElementById(
        "area"
    ).textContent =
        record.area;
}


// ============================================================
// FILE UPLOAD
// ============================================================

async function uploadRecord() {

    const input =
        document.getElementById(
            "landFile"
        );

    const result =
        document.getElementById(
            "uploadResult"
        );


    if (!input.files.length) {

        result.textContent =
            "Please choose a file first.";

        result.className =
            "small-result error";

        return;
    }


    const formData =
        new FormData();

    formData.append(
        "file",
        input.files[0]
    );


    result.textContent =
        "Uploading...";

    result.className =
        "small-result";


    try {

        const data =
            await api(
                "/upload",
                {
                    method: "POST",
                    body: formData
                }
            );


        result.textContent =
            `${data.message} SHA-256: ${data.uploaded_file.sha256.substring(0, 24)}...`;


        result.className =
            "small-result success";


        updateLandRecord(
            data.land_record
        );


        await refreshLogs();

    }


    catch (error) {

        result.textContent =
            error.message;

        result.className =
            "small-result error";

    }

}


// ============================================================
// ENABLE SECURITY
// ============================================================

async function enableSecurity() {

    try {

        await api(
            "/enable-security",
            {
                method: "POST"
            }
        );


        setSystemUI(true);


        showSecurityMessage(
            "✓ Proposed security system is now active. Run the same attack again.",
            "success"
        );


        await refreshLogs();

    }


    catch (error) {

        showSecurityMessage(
            error.message,
            "error"
        );

    }

}


// ============================================================
// DISABLE SECURITY
// ============================================================

async function disableSecurity() {

    try {

        await api(
            "/disable-security",
            {
                method: "POST"
            }
        );


        setSystemUI(false);


        showSecurityMessage(
            "Current workflow restored. You can demonstrate the attack again.",
            "warning"
        );


        await refreshLogs();

    }


    catch (error) {

        showSecurityMessage(
            error.message,
            "error"
        );

    }

}


// ============================================================
// ATTACK NAMES
// ============================================================

const attackNames = {

    certificate:
        "Forged Certificate / MITM",

    replay:
        "Replay Attack",

    insider:
        "Malicious Insider",

    tamper:
        "Record Tampering"
};


// ============================================================
// RUN ATTACK
// ============================================================

async function simulateAttack(type) {

    const resultBox =
        document.getElementById(
            "attackResult"
        );


    resultBox.className =
        "attack-result running";


    resultBox.innerHTML = `

        <strong>
            Running ${attackNames[type]}...
        </strong>

        <span>
            Check the Flask terminal for backend logs.
        </span>

    `;


    const endpoints = {

        certificate:
            "/attack/certificate",

        replay:
            "/attack/replay",

        insider:
            "/attack/insider",

        tamper:
            "/attack/tamper"
    };


    try {

        const data =
            await api(
                endpoints[type],
                {
                    method: "POST"
                }
            );


        displayAttackResult(
            data
        );


        await refreshLogs();

    }


    catch (error) {

        resultBox.className =
            "attack-result blocked";


        resultBox.innerHTML = `

            <strong>
                Server Error
            </strong>

            <span>
                ${escapeHtml(error.message)}
            </span>

        `;

    }

}


// ============================================================
// DISPLAY ATTACK RESULT
// ============================================================

function displayAttackResult(data) {

    const resultBox =
        document.getElementById(
            "attackResult"
        );


    // ========================================================
    // BLOCKED
    // ========================================================

    if (data.blocked) {

        resultBox.className =
            "attack-result blocked";


        resultBox.innerHTML = `

            <div class="result-icon">
                🛡️
            </div>

            <div>

                <strong>
                    ATTACK BLOCKED
                </strong>

                <span>
                    ${escapeHtml(data.message)}
                </span>

                <small>
                    ${escapeHtml(data.reason)}
                </small>

            </div>

        `;

        return;
    }


    // ========================================================
    // SUCCESSFUL ATTACK
    // ========================================================

    resultBox.className =
        "attack-result successful";


    resultBox.innerHTML = `

        <div class="result-icon">
            ⚠
        </div>

        <div>

            <strong>
                ATTACK SUCCESSFUL
            </strong>

            <span>
                ${escapeHtml(data.message)}
            </span>

            <small>
                ${escapeHtml(data.reason)}
            </small>

        </div>

    `;
}


// ============================================================
// REFRESH LOGS
// ============================================================

async function refreshLogs() {

    try {

        const data =
            await api("/logs");

        renderLogs(
            data.logs
        );

    }

    catch (error) {

        console.error(error);

    }

}


// ============================================================
// DISPLAY LOGS
// ============================================================

function renderLogs(logs) {

    const container =
        document.getElementById(
            "logs"
        );


    if (!logs || logs.length === 0) {

        container.innerHTML = `

            <div class="empty-log">
                No security events yet.
            </div>

        `;

        return;
    }


    container.innerHTML =
        logs.map(
            log => {

                let levelClass =
                    "log-info";


                if (
                    log.level === "ATTACK"
                ) {

                    levelClass =
                        "log-attack";
                }


                if (
                    log.level === "CRITICAL"
                ) {

                    levelClass =
                        "log-critical";
                }


                if (
                    log.level === "SECURITY"
                ) {

                    levelClass =
                        "log-security";
                }


                if (
                    log.level === "WARNING"
                ) {

                    levelClass =
                        "log-warning";
                }


                return `

                    <div
                        class="log-line ${levelClass}"
                    >

                        <span class="log-time">
                            ${escapeHtml(log.time)}
                        </span>

                        <span class="log-level">
                            [${escapeHtml(log.level)}]
                        </span>

                        <span>
                            ${escapeHtml(log.message)}
                        </span>

                    </div>

                `;

            }
        ).join("");

}


// ============================================================
// RESET
// ============================================================

async function resetDemo() {

    try {

        const data =
            await api(
                "/reset",
                {
                    method: "POST"
                }
            );


        setSystemUI(false);


        document.getElementById(
            "attackResult"
        ).className =
            "attack-result neutral";


        document.getElementById(
            "attackResult"
        ).innerHTML = `

            <strong>
                Demo reset.
            </strong>

            <span>
                The current workflow is active again.
            </span>

        `;


        document.getElementById(
            "uploadResult"
        ).textContent = "";


        showSecurityMessage(
            "Demo reset successfully.",
            "info"
        );


        updateLandRecord(
            data.land_record
        );


        await refreshLogs();

    }


    catch (error) {

        showSecurityMessage(
            error.message,
            "error"
        );

    }

}


// ============================================================
// HTML ESCAPING
// ============================================================

function escapeHtml(value) {

    if (
        value === undefined ||
        value === null
    ) {

        return "";

    }


    return String(value)

        .replaceAll(
            "&",
            "&amp;"
        )

        .replaceAll(
            "<",
            "&lt;"
        )

        .replaceAll(
            ">",
            "&gt;"
        )

        .replaceAll(
            '"',
            "&quot;"
        )

        .replaceAll(
            "'",
            "&#039;"
        );
}


// ============================================================
// START
// ============================================================

document.addEventListener(
    "DOMContentLoaded",
    async () => {

        await loadStatus();

        await refreshLogs();


        // Keep browser log panel updated.
        setInterval(
            refreshLogs,
            2000
        );

    }
);