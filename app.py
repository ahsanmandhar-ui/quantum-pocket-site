from flask import Flask, jsonify, request, render_template, send_from_directory
from flask_cors import CORS
import numpy as np
import json
import os
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__, static_folder='.', template_folder='.')
CORS(app)

class QuantumSimulator:
    """Advanced Quantum Circuit Simulator with multiple qubits support"""
    
    def __init__(self):
        self.reset()
    
    def reset(self):
        """Reset the quantum simulator to initial state"""
        self.num_qubits = 0
        self.state_vector = np.array([1.0 + 0j])  # |0⟩ state
        self.circuit_history = []
        self.measurement_results = []
    
    def initialize_qubits(self, num_qubits):
        """Initialize quantum register with specified number of qubits"""
        self.num_qubits = num_qubits
        # Initialize to |00...0⟩ state
        self.state_vector = np.zeros(2**num_qubits, dtype=complex)
        self.state_vector[0] = 1.0 + 0j
        self.circuit_history = []
        self.measurement_results = []
        
        logger.info(f"Initialized {num_qubits} qubit quantum register")
        return {"status": "success", "qubits": num_qubits}
    
    def apply_gate(self, gate_type, qubit_index, control_qubit=None, angle=None):
        """Apply quantum gate to the circuit"""
        if qubit_index >= self.num_qubits:
            return {"status": "error", "message": "Qubit index out of range"}
        
        # Create gate matrix based on type
        if gate_type == "X":
            gate_matrix = np.array([[0, 1], [1, 0]], dtype=complex)
        elif gate_type == "Y":
            gate_matrix = np.array([[0, -1j], [1j, 0]], dtype=complex)
        elif gate_type == "Z":
            gate_matrix = np.array([[1, 0], [0, -1]], dtype=complex)
        elif gate_type == "H":
            gate_matrix = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
        elif gate_type == "S":
            gate_matrix = np.array([[1, 0], [0, 1j]], dtype=complex)
        elif gate_type == "T":
            gate_matrix = np.array([[1, 0], [0, np.exp(1j * np.pi / 4)]], dtype=complex)
        elif gate_type == "RX" and angle is not None:
            cos_half = np.cos(angle / 2)
            sin_half = np.sin(angle / 2)
            gate_matrix = np.array([[cos_half, -1j * sin_half], 
                                  [-1j * sin_half, cos_half]], dtype=complex)
        elif gate_type == "RY" and angle is not None:
            cos_half = np.cos(angle / 2)
            sin_half = np.sin(angle / 2)
            gate_matrix = np.array([[cos_half, -sin_half], 
                                  [sin_half, cos_half]], dtype=complex)
        elif gate_type == "RZ" and angle is not None:
            gate_matrix = np.array([[np.exp(-1j * angle / 2), 0], 
                                  [0, np.exp(1j * angle / 2)]], dtype=complex)
        else:
            return {"status": "error", "message": f"Unknown gate type: {gate_type}"}
        
        # Apply single qubit gate
        if control_qubit is None:
            self._apply_single_qubit_gate(gate_matrix, qubit_index)
        else:
            # Apply controlled gate
            self._apply_controlled_gate(gate_matrix, control_qubit, qubit_index)
        
        # Record in circuit history
        gate_info = {
            "type": gate_type,
            "target": qubit_index,
            "control": control_qubit,
            "angle": angle,
            "timestamp": datetime.now().isoformat()
        }
        self.circuit_history.append(gate_info)
        
        return {"status": "success", "gate": gate_info}
    
    def _apply_single_qubit_gate(self, gate_matrix, qubit_index):
        """Apply single qubit gate to state vector"""
        # Create full system gate matrix
        gates = []
        for i in range(self.num_qubits):
            if i == qubit_index:
                gates.append(gate_matrix)
            else:
                gates.append(np.eye(2, dtype=complex))
        
        # Tensor product to create full gate
        full_gate = gates[0]
        for gate in gates[1:]:
            full_gate = np.kron(full_gate, gate)
        
        # Apply gate to state vector
        self.state_vector = full_gate @ self.state_vector
    
    def _apply_controlled_gate(self, gate_matrix, control_qubit, target_qubit):
        """Apply controlled gate (like CNOT)"""
        # For simplicity, implementing CNOT specifically
        if gate_matrix.shape == (2, 2) and np.allclose(gate_matrix, np.array([[0, 1], [1, 0]])):
            # This is a CNOT gate
            new_state = np.zeros_like(self.state_vector)
            
            for i in range(len(self.state_vector)):
                # Convert index to binary representation
                binary = format(i, f'0{self.num_qubits}b')
                bits = [int(b) for b in binary]
                
                # Apply CNOT logic
                if bits[control_qubit] == 1:
                    bits[target_qubit] = 1 - bits[target_qubit]
                
                # Convert back to index
                new_index = int(''.join(map(str, bits)), 2)
                new_state[new_index] = self.state_vector[i]
            
            self.state_vector = new_state
    
    def measure_qubit(self, qubit_index):
        """Measure a specific qubit"""
        if qubit_index >= self.num_qubits:
            return {"status": "error", "message": "Qubit index out of range"}
        
        # Calculate probabilities
        prob_0 = 0
        prob_1 = 0
        
        for i, amplitude in enumerate(self.state_vector):
            binary = format(i, f'0{self.num_qubits}b')
            if binary[qubit_index] == '0':
                prob_0 += abs(amplitude) ** 2
            else:
                prob_1 += abs(amplitude) ** 2
        
        # Quantum measurement (collapse)
        result = 0 if np.random.random() < prob_0 else 1
        
        # Collapse state vector
        new_state = np.zeros_like(self.state_vector)
        norm = 0
        
        for i, amplitude in enumerate(self.state_vector):
            binary = format(i, f'0{self.num_qubits}b')
            if int(binary[qubit_index]) == result:
                new_state[i] = amplitude
                norm += abs(amplitude) ** 2
        
        # Normalize
        if norm > 0:
            new_state /= np.sqrt(norm)
        
        self.state_vector = new_state
        
        measurement = {
            "qubit": qubit_index,
            "result": result,
            "probability_0": prob_0,
            "probability_1": prob_1,
            "timestamp": datetime.now().isoformat()
        }
        
        self.measurement_results.append(measurement)
        return {"status": "success", "measurement": measurement}
    
    def get_state_probabilities(self):
        """Get probability distribution of all basis states"""
        probabilities = {}
        for i, amplitude in enumerate(self.state_vector):
            binary_state = format(i, f'0{self.num_qubits}b')
            probability = abs(amplitude) ** 2
            if probability > 1e-10:  # Only include non-negligible probabilities
                probabilities[binary_state] = float(probability)
        
        return probabilities
    
    def get_circuit_info(self):
        """Get complete circuit information"""
        return {
            "num_qubits": self.num_qubits,
            "circuit_history": self.circuit_history,
            "measurement_results": self.measurement_results,
            "state_probabilities": self.get_state_probabilities(),
            "state_vector": [{"real": float(amp.real), "imag": float(amp.imag)} 
                           for amp in self.state_vector]
        }

# Global quantum simulator instance
quantum_sim = QuantumSimulator()

# Educational content database
QUANTUM_LESSONS = {
    "basics": {
        "title": "Quantum Computing Basics",
        "lessons": [
            {
                "id": "qubits",
                "title": "Understanding Qubits",
                "content": "A qubit is the basic unit of quantum information...",
                "interactive": True
            },
            {
                "id": "superposition",
                "title": "Quantum Superposition",
                "content": "Superposition allows qubits to exist in multiple states...",
                "interactive": True
            },
            {
                "id": "entanglement",
                "title": "Quantum Entanglement",
                "content": "Entanglement creates correlations between qubits...",
                "interactive": True
            }
        ]
    },
    "gates": {
        "title": "Quantum Gates",
        "lessons": [
            {
                "id": "pauli-gates",
                "title": "Pauli Gates (X, Y, Z)",
                "content": "The Pauli gates are fundamental single-qubit operations...",
                "interactive": True
            },
            {
                "id": "hadamard",
                "title": "Hadamard Gate",
                "content": "The Hadamard gate creates superposition...",
                "interactive": True
            },
            {
                "id": "controlled-gates",
                "title": "Controlled Gates",
                "content": "Controlled gates operate on multiple qubits...",
                "interactive": True
            }
        ]
    }
}

@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template('index.html')

@app.route('/api/quantum/initialize', methods=['POST'])
def initialize_quantum_circuit():
    """Initialize quantum circuit with specified number of qubits"""
    data = request.get_json()
    num_qubits = data.get('qubits', 1)
    
    if num_qubits < 1 or num_qubits > 10:  # Limit to prevent memory issues
        return jsonify({"status": "error", "message": "Number of qubits must be between 1 and 10"}), 400
    
    result = quantum_sim.initialize_qubits(num_qubits)
    return jsonify(result)

@app.route('/api/quantum/gate', methods=['POST'])
def apply_quantum_gate():
    """Apply quantum gate to circuit"""
    data = request.get_json()
    gate_type = data.get('gate')
    qubit_index = data.get('qubit')
    control_qubit = data.get('control')
    angle = data.get('angle')
    
    if gate_type is None or qubit_index is None:
        return jsonify({"status": "error", "message": "Gate type and qubit index required"}), 400
    
    result = quantum_sim.apply_gate(gate_type, qubit_index, control_qubit, angle)
    return jsonify(result)

@app.route('/api/quantum/measure', methods=['POST'])
def measure_quantum_qubit():
    """Measure specific qubit"""
    data = request.get_json()
    qubit_index = data.get('qubit')
    
    if qubit_index is None:
        return jsonify({"status": "error", "message": "Qubit index required"}), 400
    
    result = quantum_sim.measure_qubit(qubit_index)
    return jsonify(result)

@app.route('/api/quantum/state', methods=['GET'])
def get_quantum_state():
    """Get current quantum circuit state"""
    circuit_info = quantum_sim.get_circuit_info()
    return jsonify(circuit_info)

@app.route('/api/quantum/reset', methods=['POST'])
def reset_quantum_circuit():
    """Reset quantum circuit"""
    quantum_sim.reset()
    return jsonify({"status": "success", "message": "Circuit reset"})

@app.route('/api/lessons', methods=['GET'])
def get_lessons():
    """Get all available lessons"""
    return jsonify(QUANTUM_LESSONS)

@app.route('/api/lessons/<category>', methods=['GET'])
def get_lesson_category(category):
    """Get lessons for specific category"""
    if category in QUANTUM_LESSONS:
        return jsonify(QUANTUM_LESSONS[category])
    return jsonify({"status": "error", "message": "Category not found"}), 404

@app.route('/api/lessons/<category>/<lesson_id>', methods=['GET'])
def get_specific_lesson(category, lesson_id):
    """Get specific lesson content"""
    if category in QUANTUM_LESSONS:
        lessons = QUANTUM_LESSONS[category]["lessons"]
        lesson = next((l for l in lessons if l["id"] == lesson_id), None)
        if lesson:
            return jsonify(lesson)
    return jsonify({"status": "error", "message": "Lesson not found"}), 404

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "quantum_simulator": "ready"
    })

# Serve static files
@app.route('/css/<path:filename>')
def serve_css(filename):
    return send_from_directory('css', filename)

@app.route('/js/<path:filename>')
def serve_js(filename):
    return send_from_directory('js', filename)

@app.route('/images/<path:filename>')
def serve_images(filename):
    return send_from_directory('images', filename)

if __name__ == '__main__':
    logger.info("Starting Quantum Pocket Flask Server...")
    logger.info("Quantum Simulator initialized and ready")
    app.run(debug=True, host='0.0.0.0', port=5000)
