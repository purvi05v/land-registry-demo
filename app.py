from flask import Flask, render_template, request, jsonify
from pathlib import Path
from datetime import datetime
import hashlib
import os

app = Flask(__name__)

# ============================================================
# CONFIGURATION
# ============================================================

UPLOAD_FOLDER = Path("uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)

app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB


# ============================================================
# MAIN SECURITY FLAG
# ============================================================

# False = Current / vulnerable system
# True  = Proposed secure system

PROPOSED_SYSTEM = False


# ============================================================
# DEMO LAND RECORD
# ============================================================

land_record = {
    "plot_id": "KA-BLR-10427",
    "district": "Bengaluru Rural",
    "owner": "Meera Rao",
    "area": "2.4 acres",
    "status": "Registered"
}


# ============================================================
# DEMO STATE
# ============================================================

# Used for replay protection
processed_nonces = set()

# Backend security log
security_logs = []

# Uploaded file information
uploaded_file = None


# ============================================================
# LOGGING
# ============================================================

def log_event(message, level="INFO"):
    """
    Prints an event to the Flask terminal and also stores it
    so the frontend can display the same events.
    """

    timestamp = datetime.now().strftime("%H:%M:%S")

    line = f"[{timestamp}] [{level}] {message}"

    # This is what you will see in the VS Code terminal.
    print(line, flush=True)

    security_logs.insert(
        0,
        {
            "time": timestamp,
            "level": level,
            "message": message
        }
    )

    # Keep only the latest 100 logs
    del security_logs[100:]


# ============================================================
# CRYPTOGRAPHY
# ============================================================

def sha256_text(value):
    """
    Generate SHA-256 hash for a string.
    """

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def sha256_bytes(data):
    """
    Generate SHA-256 hash for file/data bytes.
    """

    return hashlib.sha256(data).hexdigest()


# ============================================================
# CERTIFICATE PINNING DEMO
# ============================================================

# This represents the legitimate certificate of the
# land registry server.

TRUSTED_CERTIFICATE = "TRUSTED-LAND-REGISTRY-CERTIFICATE-V1"

PINNED_FINGERPRINT = sha256_text(
    TRUSTED_CERTIFICATE
).upper()


# ============================================================
# SECURITY STATUS
# ============================================================

def get_security_status():

    return {
        "certificate_pinning": PROPOSED_SYSTEM,
        "replay_protection": PROPOSED_SYSTEM,
        "multisig": PROPOSED_SYSTEM,
        "hash_integrity": PROPOSED_SYSTEM
    }


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/")
def index():

    return render_template("index.html")


# ============================================================
# SYSTEM STATUS
# ============================================================

@app.route("/status")
def status():

    return jsonify({

        "proposed_system": PROPOSED_SYSTEM,

        "land_record": land_record,

        "uploaded_file": uploaded_file,

        "security": get_security_status(),

        "pinned_fingerprint": PINNED_FINGERPRINT
    })


# ============================================================
# LAND RECORD UPLOAD
# ============================================================

@app.route("/upload", methods=["POST"])
def upload():

    global uploaded_file

    log_event(
        "Land record upload request received."
    )

    if "file" not in request.files:

        log_event(
            "No file was attached.",
            "WARNING"
        )

        return jsonify({
            "success": False,
            "message": "Please select a file."
        }), 400

    file = request.files["file"]

    if file.filename == "":

        log_event(
            "Upload rejected because filename is empty.",
            "WARNING"
        )

        return jsonify({
            "success": False,
            "message": "Please select a file."
        }), 400

    # Prevent directory traversal.
    filename = os.path.basename(file.filename)

    save_path = UPLOAD_FOLDER / filename

    file.save(save_path)

    file_data = save_path.read_bytes()

    uploaded_file = {

        "filename": filename,

        "size": len(file_data),

        "sha256": sha256_bytes(file_data)
    }

    log_event(
        f"Land record '{filename}' uploaded successfully."
    )

    log_event(
        f"Current registered owner: {land_record['owner']}"
    )

    return jsonify({

        "success": True,

        "message": f"Land record '{filename}' uploaded.",

        "uploaded_file": uploaded_file,

        "land_record": land_record
    })


# ============================================================
# ENABLE PROPOSED SYSTEM
# ============================================================

@app.route("/enable-security", methods=["POST"])
def enable_security():

    global PROPOSED_SYSTEM

    PROPOSED_SYSTEM = True

    log_event(
        "==================================================",
        "SECURITY"
    )

    log_event(
        "PROPOSED SECURITY SYSTEM ENABLED",
        "SECURITY"
    )

    log_event(
        "Certificate pinning: ENABLED",
        "SECURITY"
    )

    log_event(
        "Replay protection: ENABLED",
        "SECURITY"
    )

    log_event(
        "2-of-3 multi-signature authorization: ENABLED",
        "SECURITY"
    )

    log_event(
        "SHA-256 integrity checking: ENABLED",
        "SECURITY"
    )

    log_event(
        "==================================================",
        "SECURITY"
    )

    return jsonify({

        "success": True,

        "proposed_system": True,

        "message":
            "Proposed security system is now active."
    })


# ============================================================
# DISABLE PROPOSED SYSTEM
# ============================================================

@app.route("/disable-security", methods=["POST"])
def disable_security():

    global PROPOSED_SYSTEM

    PROPOSED_SYSTEM = False

    log_event(
        "PROPOSED SECURITY SYSTEM DISABLED",
        "WARNING"
    )

    log_event(
        "Returned to current/vulnerable workflow.",
        "WARNING"
    )

    return jsonify({

        "success": True,

        "proposed_system": False,

        "message":
            "Returned to current system."
    })


# ============================================================
# ATTACK 1
# FORGED CERTIFICATE / MITM
# ============================================================

@app.route("/attack/certificate", methods=["POST"])
def certificate_attack():

    log_event(
        "--------------------------------------------------",
        "ATTACK"
    )

    log_event(
        "SIMULATING FORGED CERTIFICATE / MITM ATTACK",
        "ATTACK"
    )

    log_event(
        "Attacker intercepts the land-registry connection.",
        "ATTACK"
    )

    # Fake certificate controlled by attacker
    forged_certificate = "ATTACKER-FORGED-CERTIFICATE"

    forged_fingerprint = sha256_text(
        forged_certificate
    ).upper()

    log_event(
        f"Presented certificate fingerprint: "
        f"{forged_fingerprint[:32]}...",
        "ATTACK"
    )

    # --------------------------------------------------------
    # CURRENT SYSTEM
    # --------------------------------------------------------

    if not PROPOSED_SYSTEM:

        log_event(
            "Current system accepts the presented certificate.",
            "ATTACK"
        )

        log_event(
            "Attacker modifies the transfer request.",
            "ATTACK"
        )

        log_event(
            "ATTACK SUCCESSFUL - unauthorized request reached registry.",
            "CRITICAL"
        )

        return jsonify({

            "success": True,

            "blocked": False,

            "attack":
                "Forged Certificate / MITM",

            "message":
                "Attack succeeded in the current workflow.",

            "reason":
                "The current workflow does not perform certificate pinning."
        })

    # --------------------------------------------------------
    # PROPOSED SYSTEM
    # --------------------------------------------------------

    log_event(
        "Proposed system is active.",
        "SECURITY"
    )

    log_event(
        "Checking certificate against pinned fingerprint...",
        "SECURITY"
    )

    if forged_fingerprint != PINNED_FINGERPRINT:

        log_event(
            "CERTIFICATE FINGERPRINT MISMATCH.",
            "SECURITY"
        )

        log_event(
            "MITM / forged certificate detected.",
            "SECURITY"
        )

        log_event(
            "ATTACK BLOCKED by certificate pinning.",
            "SECURITY"
        )

        return jsonify({

            "success": False,

            "blocked": True,

            "attack":
                "Forged Certificate / MITM",

            "message":
                "Attack blocked by certificate pinning.",

            "reason":
                "Presented certificate does not match the pinned trusted certificate."
        })


# ============================================================
# ATTACK 2
# REPLAY ATTACK
# ============================================================

@app.route("/attack/replay", methods=["POST"])
def replay_attack():

    log_event(
        "--------------------------------------------------",
        "ATTACK"
    )

    log_event(
        "SIMULATING REPLAY ATTACK",
        "ATTACK"
    )

    replay_nonce = "TX-DEMO-001"

    log_event(
        f"Captured transaction nonce: {replay_nonce}",
        "ATTACK"
    )

    log_event(
        "Attacker resends the captured transaction.",
        "ATTACK"
    )

    # --------------------------------------------------------
    # CURRENT SYSTEM
    # --------------------------------------------------------

    if not PROPOSED_SYSTEM:

        # Pretend that the original transaction was accepted.
        processed_nonces.add(replay_nonce)

        log_event(
            "Current system does not validate transaction reuse.",
            "ATTACK"
        )

        log_event(
            "REPLAY ATTACK SUCCESSFUL - duplicate transaction accepted.",
            "CRITICAL"
        )

        return jsonify({

            "success": True,

            "blocked": False,

            "attack":
                "Replay Attack",

            "message":
                "Replay attack succeeded in the current workflow.",

            "reason":
                "The current workflow does not reject reused transaction nonces."
        })

    # --------------------------------------------------------
    # PROPOSED SYSTEM
    # --------------------------------------------------------

    log_event(
        "Proposed system is active.",
        "SECURITY"
    )

    log_event(
        "Checking transaction nonce...",
        "SECURITY"
    )

    if replay_nonce in processed_nonces:

        log_event(
            f"Nonce {replay_nonce} has already been used.",
            "SECURITY"
        )

        log_event(
            "REPLAY ATTACK BLOCKED by nonce validation.",
            "SECURITY"
        )

        return jsonify({

            "success": False,

            "blocked": True,

            "attack":
                "Replay Attack",

            "message":
                "Replay attack blocked by nonce validation.",

            "reason":
                "This transaction nonce has already been processed."
        })

    # This case normally happens after a reset.
    processed_nonces.add(replay_nonce)

    log_event(
        f"Nonce {replay_nonce} recorded.",
        "SECURITY"
    )

    return jsonify({

        "success": False,

        "blocked": True,

        "attack":
            "Replay Attack",

        "message":
            "Transaction accepted only as a new transaction.",

        "reason":
            "This nonce had not been used before."
    })


# ============================================================
# ATTACK 3
# MALICIOUS INSIDER
# ============================================================

@app.route("/attack/insider", methods=["POST"])
def insider_attack():

    log_event(
        "--------------------------------------------------",
        "ATTACK"
    )

    log_event(
        "SIMULATING MALICIOUS INSIDER ATTACK",
        "ATTACK"
    )

    log_event(
        "One corrupt official attempts to approve a land transfer.",
        "ATTACK"
    )

    # Only one official is cooperating with attacker.
    approvals = ["OFFICIAL-A"]

    log_event(
        f"Approvals received: {approvals}",
        "ATTACK"
    )

    # --------------------------------------------------------
    # CURRENT SYSTEM
    # --------------------------------------------------------

    if not PROPOSED_SYSTEM:

        log_event(
            "Current workflow accepts a single official approval.",
            "ATTACK"
        )

        log_event(
            "INSIDER ATTACK SUCCESSFUL - unauthorized transfer approved.",
            "CRITICAL"
        )

        return jsonify({

            "success": True,

            "blocked": False,

            "attack":
                "Malicious Insider",

            "message":
                "Insider attack succeeded in the current workflow.",

            "reason":
                "Only one official approval is required."
        })

    # --------------------------------------------------------
    # PROPOSED SYSTEM
    # --------------------------------------------------------

    log_event(
        "Proposed system is active.",
        "SECURITY"
    )

    log_event(
        "2-of-3 multi-signature policy is required.",
        "SECURITY"
    )

    log_event(
        f"Current approvals: {len(approvals)}/2 required.",
        "SECURITY"
    )

    if len(approvals) < 2:

        log_event(
            "INSUFFICIENT SIGNATURES.",
            "SECURITY"
        )

        log_event(
            "INSIDER ATTACK BLOCKED by multi-signature authorization.",
            "SECURITY"
        )

        return jsonify({

            "success": False,

            "blocked": True,

            "attack":
                "Malicious Insider",

            "message":
                "Insider attack blocked by 2-of-3 multi-signature authorization.",

            "reason":
                "One official cannot authorize the transaction alone."
        })


# ============================================================
# ATTACK 4
# LAND RECORD TAMPERING
# ============================================================

@app.route("/attack/tamper", methods=["POST"])
def tamper_attack():

    log_event(
        "--------------------------------------------------",
        "ATTACK"
    )

    log_event(
        "SIMULATING LAND RECORD TAMPERING",
        "ATTACK"
    )

    # Original record
    original_record = str(
        sorted(land_record.items())
    )

    original_hash = sha256_text(
        original_record
    )

    # Attacker changes owner
    tampered_record = dict(land_record)

    tampered_record["owner"] = "ATTACKER NAME"

    tampered_data = str(
        sorted(tampered_record.items())
    )

    tampered_hash = sha256_text(
        tampered_data
    )

    log_event(
        f"Original SHA-256: {original_hash[:32]}...",
        "ATTACK"
    )

    log_event(
        "Attacker changes the owner field.",
        "ATTACK"
    )

    log_event(
        f"Modified SHA-256: {tampered_hash[:32]}...",
        "ATTACK"
    )

    # --------------------------------------------------------
    # CURRENT SYSTEM
    # --------------------------------------------------------

    if not PROPOSED_SYSTEM:

        log_event(
            "Current workflow does not verify the record hash.",
            "ATTACK"
        )

        log_event(
            "RECORD TAMPERING SUCCESSFUL - modified data would be accepted.",
            "CRITICAL"
        )

        return jsonify({

            "success": True,

            "blocked": False,

            "attack":
                "Record Tampering",

            "message":
                "Record tampering succeeded in the current workflow.",

            "reason":
                "No integrity hash is checked before accepting the modified record.",

            "original_hash":
                original_hash,

            "tampered_hash":
                tampered_hash
        })

    # --------------------------------------------------------
    # PROPOSED SYSTEM
    # --------------------------------------------------------

    log_event(
        "Proposed system is active.",
        "SECURITY"
    )

    log_event(
        "Recalculating SHA-256 record hash...",
        "SECURITY"
    )

    if original_hash != tampered_hash:

        log_event(
            "HASH MISMATCH DETECTED.",
            "SECURITY"
        )

        log_event(
            "RECORD TAMPERING BLOCKED by integrity verification.",
            "SECURITY"
        )

        return jsonify({

            "success": False,

            "blocked": True,

            "attack":
                "Record Tampering",

            "message":
                "Record tampering blocked by SHA-256 integrity verification.",

            "reason":
                "The modified record produces a different SHA-256 hash.",

            "original_hash":
                original_hash,

            "tampered_hash":
                tampered_hash
        })


# ============================================================
# GET BACKEND LOGS
# ============================================================

@app.route("/logs")
def logs():

    return jsonify({
        "logs": security_logs
    })


# ============================================================
# RESET DEMO
# ============================================================

@app.route("/reset", methods=["POST"])
def reset():

    global PROPOSED_SYSTEM
    global land_record
    global processed_nonces
    global security_logs
    global uploaded_file

    PROPOSED_SYSTEM = False

    land_record = {

        "plot_id":
            "KA-BLR-10427",

        "district":
            "Bengaluru Rural",

        "owner":
            "Meera Rao",

        "area":
            "2.4 acres",

        "status":
            "Registered"
    }

    processed_nonces = set()

    security_logs = []

    uploaded_file = None

    log_event(
        "Demo reset. Current system is active."
    )

    return jsonify({

        "success": True,

        "message":
            "Demo reset successfully.",

        "proposed_system":
            False,

        "land_record":
            land_record
    })


# ============================================================
# START FLASK
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 60)
    print(" LAND REGISTRY SECURITY DEMO")
    print("=" * 60)
    print(" Current system: ACTIVE")
    print(" Proposed security system: DISABLED")
    print()
    print(
        " Open: http://127.0.0.1:5000"
    )
    print("=" * 60)
    print()

    log_event(
        "Flask server started."
    )

    app.run(debug=True)