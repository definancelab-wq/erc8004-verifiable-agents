// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "forge-std/Test.sol";
import "../contracts/CircuitBreaker.sol";

contract RiskMonitorTest is Test {
    CircuitBreaker internal breaker;
    address internal multisig = address(0xA11CE);
    uint256 internal constant TIMELOCK = 1 hours;
    uint256 internal constant MAX_QUEUE = 100 ether;

    function setUp() public {
        breaker = new CircuitBreaker(multisig, TIMELOCK, MAX_QUEUE);
    }

    /// @notice Invariant 1: Pause proposals MUST revert when zkML/TEE evidence is invalid.
    function testFuzz_PauseRevertsWithoutValidEvidence(bytes32 inputHash) public {
        vm.expectRevert(CircuitBreaker.InvalidEvidence.selector);
        breaker.proposePause(inputHash, false);
        assertFalse(breaker.pendingPause());
        assertFalse(breaker.paused());
    }

    /// @notice Valid evidence schedules a time-locked pause that cannot execute early.
    function testFuzz_PauseRespectsTimelock(bytes32 inputHash, uint256 warpDelta) public {
        warpDelta = bound(warpDelta, 0, TIMELOCK - 1);

        breaker.proposePause(inputHash, true);
        assertTrue(breaker.pendingPause());

        vm.warp(block.timestamp + warpDelta);
        vm.expectRevert(CircuitBreaker.TimelockNotElapsed.selector);
        breaker.executePause();

        vm.warp(block.timestamp + TIMELOCK);
        breaker.executePause();
        assertTrue(breaker.paused());
    }

    /// @notice Invariant 2: Multi-sig owners can always veto or unpause a false-positive alert.
    function testFuzz_MultisigCanAlwaysVetoAndUnpause(bytes32 inputHash) public {
        breaker.proposePause(inputHash, true);
        vm.prank(multisig);
        breaker.vetoPendingPause();
        assertFalse(breaker.pendingPause());

        breaker.proposePause(inputHash, true);
        vm.warp(block.timestamp + TIMELOCK);
        breaker.executePause();
        assertTrue(breaker.paused());

        vm.prank(multisig);
        breaker.unpause();
        assertFalse(breaker.paused());
    }

    /// @notice Rate-limited withdrawal queue enforces outflow cap.
    function testFuzz_WithdrawalQueueRespectsCap(uint256 amount) public {
        amount = bound(amount, 0, MAX_QUEUE * 2);
        if (amount > MAX_QUEUE) {
            vm.expectRevert(CircuitBreaker.WithdrawalLimitExceeded.selector);
            breaker.queueWithdrawal(amount);
        } else {
            breaker.queueWithdrawal(amount);
            assertEq(breaker.queuedWithdrawals(), amount);
        }
    }
}
