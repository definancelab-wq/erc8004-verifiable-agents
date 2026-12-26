// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "./TEEAttestationVerifier.sol";

/**
 * @title VerifiableRiskOracle
 * @notice Writes TEE-attested risk scores on-chain and enforces a stale-heartbeat
 *         window for downstream DeFi lending and RWA vault consumers.
 */
contract VerifiableRiskOracle {
    TEEAttestationVerifier public immutable verifier;
    uint256 public immutable maxHeartbeatAge;

    uint256 public latestRiskScore;
    uint256 public latestUpdatedAt;
    bytes32 public latestMarketDataHash;

    event RiskScoreUpdated(
        uint256 indexed riskScore,
        uint256 timestamp,
        bytes32 marketDataHash
    );

    error StaleOracleScore(uint256 updatedAt, uint256 currentTime, uint256 maxAge);
    error UnverifiedAttestation();

    constructor(address _verifier, uint256 _maxHeartbeatAge) {
        verifier = TEEAttestationVerifier(_verifier);
        maxHeartbeatAge = _maxHeartbeatAge;
    }

    function publishScore(
        TEEAttestationVerifier.AttestationClaim calldata claim,
        bytes calldata signature
    ) external {
        bool ok = verifier.verifyQuote(claim, signature);
        if (!ok) revert UnverifiedAttestation();

        latestRiskScore = claim.riskScore;
        latestUpdatedAt = claim.timestamp;
        latestMarketDataHash = claim.marketDataHash;

        emit RiskScoreUpdated(claim.riskScore, claim.timestamp, claim.marketDataHash);
    }

    function getFreshRiskScore() external view returns (uint256) {
        if (block.timestamp > latestUpdatedAt + maxHeartbeatAge) {
            revert StaleOracleScore(latestUpdatedAt, block.timestamp, maxHeartbeatAge);
        }
        return latestRiskScore;
    }
}
