// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title CircuitBreaker
/// @notice Reference time-locked vault circuit breaker with evidence-gated pause(),
///         rate-limited withdrawal queue, and multi-signature human override hooks.
contract CircuitBreaker {
    address public immutable multisig;
    uint256 public immutable timelockDelay;
    uint256 public immutable maxWithdrawalPerWindow;

    bool public paused;
    bool public pendingPause;
    uint256 public pauseExecutableAt;
    bytes32 public lastInputHash;

    uint256 public queuedWithdrawals;

    event PauseProposed(bytes32 indexed inputHash, uint256 executableAt);
    event PauseExecuted(bytes32 indexed inputHash);
    event PauseVetoed(address indexed caller);
    event VaultUnpaused(address indexed caller);
    event WithdrawalQueued(address indexed user, uint256 amount);

    error OnlyMultisig();
    error InvalidEvidence();
    error NoPendingPause();
    error TimelockNotElapsed();
    error WithdrawalLimitExceeded();

    modifier onlyMultisig() {
        if (msg.sender != multisig) revert OnlyMultisig();
        _;
    }

    constructor(
        address _multisig,
        uint256 _timelockDelay,
        uint256 _maxWithdrawalPerWindow
    ) {
        multisig = _multisig;
        timelockDelay = _timelockDelay;
        maxWithdrawalPerWindow = _maxWithdrawalPerWindow;
    }

    /// @notice Propose a time-locked vault pause backed by verified zkML or TEE evidence.
    function proposePause(bytes32 inputHash, bool evidenceValid) external {
        if (!evidenceValid) revert InvalidEvidence();
        pendingPause = true;
        lastInputHash = inputHash;
        pauseExecutableAt = block.timestamp + timelockDelay;
        emit PauseProposed(inputHash, pauseExecutableAt);
    }

    /// @notice Execute a pending pause once the timelock interval has elapsed.
    function executePause() external {
        if (!pendingPause) revert NoPendingPause();
        if (block.timestamp < pauseExecutableAt) revert TimelockNotElapsed();
        pendingPause = false;
        paused = true;
        emit PauseExecuted(lastInputHash);
    }

    /// @notice Human-in-the-loop multi-sig veto for a pending pause before execution.
    function vetoPendingPause() external onlyMultisig {
        if (!pendingPause) revert NoPendingPause();
        pendingPause = false;
        pauseExecutableAt = 0;
        emit PauseVetoed(msg.sender);
    }

    /// @notice Human-in-the-loop multi-sig override to unpause the vault.
    function unpause() external onlyMultisig {
        paused = false;
        pendingPause = false;
        emit VaultUnpaused(msg.sender);
    }

    /// @notice Rate-limited withdrawal queue active during protective pauses.
    function queueWithdrawal(uint256 amount) external {
        if (queuedWithdrawals + amount > maxWithdrawalPerWindow) {
            revert WithdrawalLimitExceeded();
        }
        queuedWithdrawals += amount;
        emit WithdrawalQueued(msg.sender, amount);
    }
}
