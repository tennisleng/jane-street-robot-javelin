"""
Monte Carlo verification of the Robot Javelin solution.

This simulates millions of games to verify our analytical answer.
"""

import numpy as np
from tqdm import tqdm

def simulate_game(n_games=10_000_000, javalin_threshold=7/12):
    """
    Simulate Robot Javelin with:
    - Java-lin using threshold javalin_threshold
    - Spears using d = t* (Nash threshold) and precomputed optimal responses
    """
    
    # Constants
    t_star = (np.sqrt(5) - 1) / 2  # Nash equilibrium
    thresh_b0 = 0.5  # Spears' threshold given b=0
    thresh_b1 = (5 - np.sqrt(5)) / 4  # Spears' threshold given b=1
    
    print(f"Simulating {n_games:,} games...")
    print(f"Java-lin threshold: {javalin_threshold:.10f}")
    print(f"t* (Nash): {t_star:.10f}")
    print(f"Spears thresh (b=0): {thresh_b0}")
    print(f"Spears thresh (b=1): {thresh_b1:.10f}")
    
    # Generate all first throws
    np.random.seed(42)
    javalin_first = np.random.uniform(0, 1, n_games)
    spears_first = np.random.uniform(0, 1, n_games)
    
    # Java-lin's decision: keep if >= javalin_threshold
    javalin_keeps = javalin_first >= javalin_threshold
    
    # Java-lin's final throw
    javalin_second = np.random.uniform(0, 1, n_games)
    javalin_final = np.where(javalin_keeps, javalin_first, javalin_second)
    
    # Spears sees bit b = 1{javalin_first >= t_star}
    bit_b = javalin_first >= t_star
    
    # Spears' decision based on bit and precomputed thresholds
    spears_threshold = np.where(bit_b, thresh_b1, thresh_b0)
    spears_keeps = spears_first >= spears_threshold
    
    # Spears' final throw
    spears_second = np.random.uniform(0, 1, n_games)
    spears_final = np.where(spears_keeps, spears_first, spears_second)
    
    # Count wins (ties don't count as wins for either)
    javalin_wins = javalin_final > spears_final
    
    win_rate = np.mean(javalin_wins)
    std_err = np.std(javalin_wins) / np.sqrt(n_games)
    
    return win_rate, std_err

def main():
    print("="*70)
    print("MONTE CARLO VERIFICATION - ROBOT JAVELIN")
    print("="*70)
    
    # Expected answer
    expected = 229/192 - 5*np.sqrt(5)/16
    print(f"\nExpected answer: {expected:.10f}")
    
    # Test with optimal threshold
    print("\n" + "-"*70)
    print("Testing Java-lin threshold = 7/12 (optimal)")
    print("-"*70)
    
    win_rate, std_err = simulate_game(n_games=10_000_000, javalin_threshold=7/12)
    print(f"\nSimulated win rate: {win_rate:.10f}")
    print(f"Standard error:     {std_err:.10f}")
    print(f"Expected:           {expected:.10f}")
    print(f"Difference:         {abs(win_rate - expected):.10f}")
    print(f"Within 3σ?          {abs(win_rate - expected) < 3*std_err}")
    
    # Also test Nash equilibrium for comparison
    t_star = (np.sqrt(5) - 1) / 2
    print("\n" + "-"*70)
    print(f"Testing Java-lin threshold = t* = {t_star:.6f} (Nash)")
    print("-"*70)
    
    win_rate_nash, std_err_nash = simulate_game(n_games=10_000_000, javalin_threshold=t_star)
    print(f"\nSimulated win rate: {win_rate_nash:.10f}")
    print(f"Note: This should be worse than optimal")
    
    # Scan different thresholds
    print("\n" + "-"*70)
    print("Scanning thresholds to verify optimality")
    print("-"*70)
    
    thresholds = [0.5, 0.55, 7/12, 0.6, t_star, 0.7, 0.8]
    print(f"\n{'Threshold':>12} {'Win Rate':>14} {'Std Err':>12}")
    print("-"*40)
    
    for t in thresholds:
        wr, se = simulate_game(n_games=1_000_000, javalin_threshold=t)
        marker = " <-- optimal" if abs(t - 7/12) < 0.001 else ""
        print(f"{t:12.6f} {wr:14.10f} {se:12.10f}{marker}")
    
    print("\n" + "="*70)
    print("VERIFICATION COMPLETE")
    print("="*70)
    print(f"\nFinal Answer: {expected:.10f}")
    print("="*70)

if __name__ == "__main__":
    main()
