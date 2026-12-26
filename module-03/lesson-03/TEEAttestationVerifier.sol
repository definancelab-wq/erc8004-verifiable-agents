// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

/**
 * @title TEEAttestationVerifier
 * @notice Verifies a signed TEE attestation quote and confirms that the
 *         prompt, market data, container measurement, and risk score remain bound.
 */
contract TEEAttestationVerifier {
    address public immutable trustedEnclaveSigner;
    bytes32 public immutable expectedMeasurement;

    struct AttestationClaim {
        bytes32 promptHash;
        bytes32 marketDataHash;
        bytes32 containerMeasurement;
        uint256 riskScore;
        uint256 timestamp;
    }

    error InvalidSignature();
    error MeasurementMismatch(bytes32 actual, bytes32 expected);

    constructor(address _trustedEnclaveSigner, bytes32 _expectedMeasurement) {
        trustedEnclaveSigner = _trustedEnclaveSigner;
        expectedMeasurement = _expectedMeasurement;
    }

    function verifyQuote(
        AttestationClaim calldata claim,
        bytes calldata signature
    ) external view returns (bool) {
        if (claim.containerMeasurement != expectedMeasurement) {
            revert MeasurementMismatch(claim.containerMeasurement, expectedMeasurement);
        }

        bytes32 digest = keccak256(
            abi.encode(
                claim.promptHash,
                claim.marketDataHash,
                claim.containerMeasurement,
                claim.riskScore,
                claim.timestamp
            )
        );
        bytes32 ethSignedHash = keccak256(
            abi.encodePacked("\x19Ethereum Signed Message:\n32", digest)
        );

        address recovered = _recoverSigner(ethSignedHash, signature);
        if (recovered != trustedEnclaveSigner) {
            revert InvalidSignature();
        }
        return true;
    }

    function _recoverSigner(
        bytes32 ethSignedHash,
        bytes memory sig
    ) internal pure returns (address) {
        require(sig.length == 65, "Invalid signature length");
        bytes32 r;
        bytes32 s;
        uint8 v;
        assembly {
            r := mload(add(sig, 32))
            s := mload(add(sig, 64))
            v := byte(0, mload(add(sig, 96)))
        }
        return ecrecover(ethSignedHash, v, r, s);
    }
}
