import React, { useState, useEffect, useCallback } from 'react';
import './QuantumSimulator.css';

const QuantumSimulator = () => {
    const [numQubits, setNumQubits] = useState(2);
    const [circuitState, setCircuitState] = useState(null);
    const [selectedGate, setSelectedGate] = useState('H');
    const [selectedQubit, setSelectedQubit] = useState(0);
    const [controlQubit, setControlQubit] = useState(null);
    const [gateAngle, setGateAngle] = useState(0);
    const [measurementResults, setMeasurementResults] = useState([]);
    const [isLoading, setIsLoading] = useState(false);

    const API_BASE = 'http://localhost:5000/api';

    // Available quantum gates
    const gates = [
        { name: 'H', label: 'Hadamard', description: 'Creates superposition' },
        { name: 'X', label: 'Pauli-X', description: 'Bit flip gate' },
        { name: 'Y', label: 'Pauli-Y', description: 'Bit and phase flip' },
        { name: 'Z', label: 'Pauli-Z', description: 'Phase flip gate' },
        { name: 'S', label: 'S Gate', description: 'Phase gate (π/2)' },
        { name: 'T', label: 'T Gate', description: 'Phase gate (π/4)' },
        { name: 'RX', label: 'RX', description: 'Rotation around X-axis' },
        { name: 'RY', label: 'RY', description: 'Rotation around Y-axis' },
        { name: 'RZ', label: 'RZ', description: 'Rotation around Z-axis' }
    ];

    // Initialize quantum circuit
    const initializeCircuit = useCallback(async () => {
        setIsLoading(true);
        try {
            const response = await fetch(`${API_BASE}/quantum/initialize`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ qubits: numQubits })
            });
            const data = await response.json();
            if (data.status === 'success') {
                await fetchCircuitState();
            }
        } catch (error) {
            console.error('Error initializing circuit:', error);
        }
        setIsLoading(false);
    }, [numQubits]);

    // Fetch current circuit state
    const fetchCircuitState = async () => {
        try {
            const response = await fetch(`${API_BASE}/quantum/state`);
            const data = await response.json();
            setCircuitState(data);
        } catch (error) {
            console.error('Error fetching circuit state:', error);
        }
    };

    // Apply quantum gate
    const applyGate = async () => {
        setIsLoading(true);
        try {
            const gateData = {
                gate: selectedGate,
                qubit: selectedQubit,
                control: controlQubit,
                angle: ['RX', 'RY', 'RZ'].includes(selectedGate) ? gateAngle : null
            };

            const response = await fetch(`${API_BASE}/quantum/gate`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(gateData)
            });
            
            const data = await response.json();
            if (data.status === 'success') {
                await fetchCircuitState();
            }
        } catch (error) {
            console.error('Error applying gate:', error);
        }
        setIsLoading(false);
    };

    // Measure qubit
    const measureQubit = async (qubitIndex) => {
        setIsLoading(true);
        try {
            const response = await fetch(`${API_BASE}/quantum/measure`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ qubit: qubitIndex })
            });
            
            const data = await response.json();
            if (data.status === 'success') {
                setMeasurementResults(prev => [...prev, data.measurement]);
                await fetchCircuitState();
            }
        } catch (error) {
            console.error('Error measuring qubit:', error);
        }
        setIsLoading(false);
    };

    // Reset circuit
    const resetCircuit = async () => {
        setIsLoading(true);
        try {
            await fetch(`${API_BASE}/quantum/reset`, { method: 'POST' });
            setMeasurementResults([]);
            await initializeCircuit();
        } catch (error) {
            console.error('Error resetting circuit:', error);
        }
        setIsLoading(false);
    };

    // Initialize circuit on component mount
    useEffect(() => {
        initializeCircuit();
    }, [initializeCircuit]);

    // Render probability bars
    const renderProbabilityBars = () => {
        if (!circuitState?.state_probabilities) return null;

        const probabilities = circuitState.state_probabilities;
        const maxProb = Math.max(...Object.values(probabilities));

        return (
            <div className="probability-display">
                <h3>State Probabilities</h3>
                <div className="probability-bars">
                    {Object.entries(probabilities).map(([state, prob]) => (
                        <div key={state} className="probability-bar">
                            <div className="state-label">|{state}⟩</div>
                            <div className="bar-container">
                                <div 
                                    className="bar-fill"
                                    style={{ 
                                        width: `${(prob / maxProb) * 100}%`,
                                        background: `hsl(${prob * 360}, 70%, 50%)`
                                    }}
                                />
                            </div>
                            <div className="probability-value">
                                {(prob * 100).toFixed(1)}%
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        );
    };

    // Render circuit visualization
    const renderCircuitVisualization = () => {
        if (!circuitState) return null;

        return (
            <div className="circuit-visualization">
                <h3>Quantum Circuit</h3>
                <div className="circuit-diagram">
                    {Array.from({ length: numQubits }, (_, i) => (
                        <div key={i} className="qubit-line">
                            <div className="qubit-label">q{i}</div>
                            <div className="circuit-line">
                                {circuitState.circuit_history
                                    .filter(gate => gate.target === i || gate.control === i)
                                    .map((gate, gateIndex) => (
                                        <div key={gateIndex} className={`gate-symbol ${gate.type.toLowerCase()}`}>
                                            {gate.control === i ? '●' : gate.type}
                                        </div>
                                    ))}
                            </div>
                            <button 
                                className="measure-btn"
                                onClick={() => measureQubit(i)}
                                disabled={isLoading}
                            >
                                📏
                            </button>
                        </div>
                    ))}
                </div>
            </div>
        );
    };

    return (
        <div className="quantum-simulator">
            <div className="simulator-header">
                <h2>🔬 Quantum Circuit Simulator</h2>
                <p>Build and simulate quantum circuits interactively</p>
            </div>

            <div className="simulator-controls">
                <div className="control-group">
                    <label>Number of Qubits:</label>
                    <select 
                        value={numQubits} 
                        onChange={(e) => setNumQubits(parseInt(e.target.value))}
                        disabled={isLoading}
                    >
                        {[1, 2, 3, 4, 5].map(n => (
                            <option key={n} value={n}>{n}</option>
                        ))}
                    </select>
                    <button onClick={initializeCircuit} disabled={isLoading}>
                        Initialize
                    </button>
                </div>

                <div className="control-group">
                    <label>Gate Type:</label>
                    <select 
                        value={selectedGate} 
                        onChange={(e) => setSelectedGate(e.target.value)}
                        disabled={isLoading}
                    >
                        {gates.map(gate => (
                            <option key={gate.name} value={gate.name}>
                                {gate.label} - {gate.description}
                            </option>
                        ))}
                    </select>
                </div>

                <div className="control-group">
                    <label>Target Qubit:</label>
                    <select 
                        value={selectedQubit} 
                        onChange={(e) => setSelectedQubit(parseInt(e.target.value))}
                        disabled={isLoading}
                    >
                        {Array.from({ length: numQubits }, (_, i) => (
                            <option key={i} value={i}>Qubit {i}</option>
                        ))}
                    </select>
                </div>

                <div className="control-group">
                    <label>Control Qubit (optional):</label>
                    <select 
                        value={controlQubit || ''} 
                        onChange={(e) => setControlQubit(e.target.value ? parseInt(e.target.value) : null)}
                        disabled={isLoading}
                    >
                        <option value="">None</option>
                        {Array.from({ length: numQubits }, (_, i) => (
                            <option key={i} value={i} disabled={i === selectedQubit}>
                                Qubit {i}
                            </option>
                        ))}
                    </select>
                </div>

                {['RX', 'RY', 'RZ'].includes(selectedGate) && (
                    <div className="control-group">
                        <label>Rotation Angle (radians):</label>
                        <input 
                            type="number" 
                            step="0.1" 
                            value={gateAngle}
                            onChange={(e) => setGateAngle(parseFloat(e.target.value))}
                            disabled={isLoading}
                        />
                    </div>
                )}

                <div className="action-buttons">
                    <button 
                        className="apply-gate-btn"
                        onClick={applyGate} 
                        disabled={isLoading}
                    >
                        {isLoading ? '⏳' : '🚀'} Apply Gate
                    </button>
                    <button 
                        className="reset-btn"
                        onClick={resetCircuit} 
                        disabled={isLoading}
                    >
                        🔄 Reset Circuit
                    </button>
                </div>
            </div>

            <div className="simulator-display">
                {renderCircuitVisualization()}
                {renderProbabilityBars()}
                
                {measurementResults.length > 0 && (
                    <div className="measurement-results">
                        <h3>Measurement Results</h3>
                        <div className="results-list">
                            {measurementResults.map((result, index) => (
                                <div key={index} className="measurement-result">
                                    <span>Qubit {result.qubit}: </span>
                                    <span className={`result-value ${result.result === 1 ? 'one' : 'zero'}`}>
                                        |{result.result}⟩
                                    </span>
                                    <span className="probability-info">
                                        (P(0)={(result.probability_0 * 100).toFixed(1)}%, 
                                         P(1)={(result.probability_1 * 100).toFixed(1)}%)
                                    </span>
                                </div>
                            ))}
                        </div>
                    </div>
                )}
            </div>

            <div className="simulator-info">
                <div className="info-card">
                    <h4>🎯 How to Use</h4>
                    <ul>
                        <li>Select the number of qubits and initialize the circuit</li>
                        <li>Choose a quantum gate and target qubit</li>
                        <li>For controlled gates, select a control qubit</li>
                        <li>Apply gates to build your quantum circuit</li>
                        <li>Measure qubits to observe quantum states</li>
                        <li>Watch the probability distribution change in real-time</li>
                    </ul>
                </div>
                
                <div className="info-card">
                    <h4>🔬 Quantum Gates</h4>
                    <ul>
                        <li><strong>H (Hadamard):</strong> Creates superposition</li>
                        <li><strong>X (Pauli-X):</strong> Bit flip (quantum NOT)</li>
                        <li><strong>Y (Pauli-Y):</strong> Bit and phase flip</li>
                        <li><strong>Z (Pauli-Z):</strong> Phase flip</li>
                        <li><strong>S, T:</strong> Phase rotation gates</li>
                        <li><strong>RX, RY, RZ:</strong> Parameterized rotation gates</li>
                    </ul>
                </div>
            </div>
        </div>
    );
};

export default QuantumSimulator;
