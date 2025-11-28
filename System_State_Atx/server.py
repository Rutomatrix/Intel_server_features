#!/usr/bin/env python3

from flask import Flask, render_template, jsonify
import subprocess
import os
from pathlib import Path
from datetime import datetime
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

HOME = str(Path.home())

SCRIPTS = {
    'status': HOME + '/System_State_Reading1.sh',
    'power_on': HOME + '/Atx_Power_On.sh',
    'power_off': HOME + '/Atx_Power_Off.sh',
    'power_reset': HOME + '/Atx_Power_Reset.sh'
}


def run_script(script_path):
    try:
        result = subprocess.run(
            ['/bin/bash', script_path],
            capture_output=True,
            text=True,
            timeout=10
        )
        output = result.stdout.strip() or result.stderr.strip()
        return result.returncode == 0, output
    except subprocess.TimeoutExpired:
        return False, "Command timed out"
    except Exception as e:
        return False, str(e)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/state')
def get_state():
    success, output = run_script(SCRIPTS['status'])
    if success:
        # Normalize status response
        output = output.lower().strip()

        # Map status to display text and status category
        status_map = {
            'server off': {'state': 'SERVER OFF', 'status': 'off'},
            'shutdown': {'state': 'SHUTDOWN', 'status': 'off'},
            'hybernate': {'state': 'HYBERNATED', 'status': 'off'},
            'active': {'state': 'ACTIVE', 'status': 'active'}
        }

        # Get the matching status or default to unknown
        status_info = status_map.get(
            output,
            {'state': f"Status: {output}", 'status': 'unknown'}
        )
        return jsonify(status_info)

    return jsonify({'state': f"Error: {output}", 'status': 'error'})


@app.route('/power/on')
def power_on():
    success, output = run_script(SCRIPTS['power_on'])
    status = 'success' if success else 'error'
    return jsonify({'status': status, 'message': output})


@app.route('/power/off')
def power_off():
    success, output = run_script(SCRIPTS['power_off'])
    status = 'success' if success else 'error'
    return jsonify({'status': status, 'message': output})


@app.route('/power/reset')
def power_reset():
    success, output = run_script(SCRIPTS['power_reset'])
    status = 'success' if success else 'error'
    return jsonify({'status': status, 'message': output})


@app.route('/postcode')
def get_postcode():
    try:
        # Run minicom command with sudo
        result = subprocess.run(
            ['sudo', 'minicom', '-b', '115200', '-o', '-D', '/dev/ttyAMA0'],
            capture_output=True,
            text=True,
            timeout=10
        )

        if result.returncode == 0:
            # Get the output lines and filter empty ones
            postcodes = [
                line.strip()
                for line in result.stdout.split('\n')
                if line.strip()
            ]
            return jsonify(postcodes)
        else:
            return jsonify(
                {'error': result.stderr.strip() or 'Failed to get postcode'}
            ), 500

    except subprocess.TimeoutExpired:
        return jsonify({'error': 'Command timed out'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    # Verify scripts exist and are executable
    for name, path in SCRIPTS.items():
        if not os.path.exists(path):
            print(f"Error: Missing {name} script at {path}")
        elif not os.access(path, os.X_OK):
            print(f"Error: Script not executable: {path}")

    app.run(host='10.208.57.159', port=3333, debug=True)
