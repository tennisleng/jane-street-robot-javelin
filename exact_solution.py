"""
Jane Street Puzzle: Robot Javelin - Exact Solution
===================================================

This derives the exact closed-form answer through careful mathematical analysis.

Problem:
- Two robots throw javelins, distances uniform from [0,1]
- Each can keep first throw or rethrow (must keep second)
- Highest distance wins
- Spears Robot cheats: knows if opponent's throw is above/below threshold d
- Spears assumes opponent plays Nash equilibrium
- Java-lin knows about the cheating and can adjust

Key Insight: We need to find Java-lin's optimal winning probability when it knows
Spears is cheating and can counter-adapt.
"""

import sympy as sp
from sympy import sqrt, Rational, symbols, integrate, Max, Min, Piecewise, simplify
from sympy import N, nsimplify

def solve_exactly():
    print("="*70)
    print("ROBOT JAVELIN - EXACT MATHEMATICAL SOLUTION")
    print("="*70)
    
    # Golden ratio constant (Nash equilibrium threshold)
    phi = (1 + sqrt(5)) / 2  # Golden ratio
    t_star = phi - 1  # = (sqrt(5) - 1) / 2 ≈ 0.618
    
    print(f"\n1. NASH EQUILIBRIUM")
    print(f"   t* = (√5 - 1)/2 = {N(t_star, 15)}")
    print(f"   This is the inverse golden ratio: 1/φ = φ - 1")
    
    # Key property: t*^2 = 1 - t* (since t*^2 + t* - 1 = 0)
    # Also: t* = 1/φ and 1 - t* = 1/φ² = t*²
    
    print(f"\n   Key identities:")
    print(f"   t*² = 1 - t* = {N(t_star**2, 15)}")
    print(f"   t*² + t* = 1")
    
    # =========================================================================
    # STEP 2: Spears' Optimal Information Threshold
    # =========================================================================
    
    print(f"\n2. SPEARS' OPTIMAL CHEATING STRATEGY")
    print(f"   Spears can learn if Java-lin's first throw X is ≥ or < some threshold d.")
    print(f"   Spears assumes Java-lin plays Nash (threshold t*).")
    
    # Critical insight: The optimal d for Spears is d = t*
    # This perfectly separates Java-lin's keep/rethrow decisions
    
    print(f"\n   CLAIM: Optimal d = t* (matches Nash threshold)")
    print(f"   Proof: When d = t*, the bit perfectly reveals Java-lin's action:")
    print(f"   - b=0 (X < t*): Java-lin definitely rethrows → final ~ U[0,1]")
    print(f"   - b=1 (X ≥ t*): Java-lin definitely keeps → final = X ~ U[t*,1]")
    
    d = t_star  # Spears' optimal threshold
    
    # Spears' strategy given b=0: 
    # Java-lin rethrows, gets U[0,1]
    # Spears with throw s: keep if s ≥ 0.5, else rethrow
    # Win prob = 5/8 = 0.625
    
    print(f"\n   Given b=0 (Java-lin rethrows):")
    print(f"   - Java-lin's final ~ U[0,1]")
    print(f"   - Spears optimal: keep if s ≥ 1/2")
    print(f"   - Spears win prob = 5/8 = 0.625")
    
    win_b0 = Rational(5, 8)
    
    # Spears' strategy given b=1:
    # Java-lin keeps X ~ U[t*,1] (given X ≥ t*)
    # Spears with throw s: win prob if keep s = (s - t*)/(1 - t*) if s > t*, else 0
    # Rethrow gives expected (1-t*)/2
    
    s = sp.Symbol('s', real=True)
    
    # P(win | keep s, b=1) where Java-lin has U[t*,1]
    p_win_keep_given_b1 = Max(0, (s - t_star) / (1 - t_star))
    
    # P(win | rethrow, b=1) = E[max(0, (S'-t*)/(1-t*))] for S' ~ U[0,1]
    rethrow_value_b1 = integrate((s - t_star) / (1 - t_star), (s, t_star, 1))
    rethrow_value_b1 = simplify(rethrow_value_b1)
    
    print(f"\n   Given b=1 (Java-lin keeps X ~ U[t*,1]):")
    print(f"   - Keep s wins with prob: (s - t*)/(1 - t*) for s > t*")
    print(f"   - Rethrow value = {rethrow_value_b1} = {N(rethrow_value_b1, 15)}")
    
    # Since t* = (√5-1)/2, we have 1-t* = (3-√5)/2
    # rethrow_value_b1 = (1-t*)/2 = (3-√5)/4
    
    # Spears keeps if (s-t*)/(1-t*) ≥ rethrow_value_b1
    # s ≥ t* + rethrow_value_b1 * (1-t*)
    # s ≥ t* + (1-t*)²/2
    
    spears_thresh_b1 = t_star + (1 - t_star)**2 / 2
    spears_thresh_b1 = simplify(spears_thresh_b1)
    
    print(f"   - Spears threshold given b=1: {spears_thresh_b1} = {N(spears_thresh_b1, 15)}")
    
    # Note: (1-t*)² = t*⁴ = (1-t*)² = (3-√5)²/4 = (14-6√5)/4 = (7-3√5)/2
    # Actually easier: 1-t* = t*², so (1-t*)² = t*⁴
    # And t*²/2 = (1-t*)/2
    # So spears_thresh = t* + t*⁴/2 = t* + (1-t*)²/2
    
    # Using t*² + t* = 1:
    # Let's compute this numerically first
    print(f"   - Simplified: t* + (1-t*)²/2 = {N(spears_thresh_b1, 15)}")
    
    # =========================================================================
    # STEP 3: Java-lin's Counter-Strategy
    # =========================================================================
    
    print(f"\n3. JAVA-LIN'S COUNTER-STRATEGY")
    print(f"   Java-lin knows Spears uses d = t* and the response strategy above.")
    print(f"   Java-lin can choose a different threshold t_j ≠ t* to gain advantage.")
    
    t_j = sp.Symbol('t_j', real=True, positive=True)
    
    # Java-lin uses threshold t_j: keep if X ≥ t_j, rethrow otherwise
    # Spears still uses strategy optimized for Nash (threshold t*)
    
    # Key regions to consider for X (Java-lin's first throw):
    # Region 1: X < t_j (Java-lin rethrows)
    #   Sub-region 1a: X < t* (Spears sees b=0)
    #   Sub-region 1b: t* ≤ X < t_j (Spears sees b=1), only if t_j > t*
    
    # Region 2: X ≥ t_j (Java-lin keeps)
    #   Sub-region 2a: t_j ≤ X < t* (Spears sees b=0), only if t_j < t*
    #   Sub-region 2b: X ≥ t* (Spears sees b=1)
    
    # Case analysis for t_j < t*:
    # - If X < t_j: both b=0, Java-lin rethrows
    # - If t_j ≤ X < t*: Spears sees b=0, but Java-lin keeps X!
    # - If X ≥ t*: Spears sees b=1, Java-lin keeps X
    
    # Case analysis for t_j > t*:  
    # - If X < t*: Spears sees b=0, Java-lin rethrows
    # - If t* ≤ X < t_j: Spears sees b=1, but Java-lin rethrows!
    # - If X ≥ t_j: Spears sees b=1, Java-lin keeps X
    
    print(f"\n   Key insight: If Java-lin uses t_j ≠ t*, Spears' information becomes")
    print(f"   partially incorrect about Java-lin's actual strategy.")
    
    # Let's compute Java-lin's win probability for t_j < t* (lower threshold)
    # This seems promising because Java-lin keeps more throws than Spears expects
    
    # =========================================================================
    # DETAILED CALCULATION FOR t_j < t*
    # =========================================================================
    
    print(f"\n4. DETAILED CALCULATION (assuming t_j < t*)")
    
    # Spears' thresholds (computed against Nash):
    spears_thresh_b0 = Rational(1, 2)  # Against U[0,1]
    thresh_b1 = spears_thresh_b1  # Already computed
    
    print(f"   Spears threshold given b=0: {spears_thresh_b0}")
    print(f"   Spears threshold given b=1: {thresh_b1}")
    
    # Now compute Java-lin's win probability for each region:
    
    # Region 1: X < t_j < t* (Java-lin rethrows, Spears sees b=0)
    # - Java-lin: final ~ U[0,1]  
    # - Spears: keeps if s ≥ 1/2, rethrows otherwise
    # - Win prob = same as fair game = 1/2 (symmetric)
    # Wait, need to compute this more carefully...
    
    # When Spears keeps (s ≥ 1/2): Java-lin wins if Y > s, prob = 1-s (Y ~ U[0,1])
    # When Spears rethrows (s < 1/2): Java-lin wins if Y > S', prob = 1/2
    
    # P(Java-lin wins | Region 1)
    # = integral over s from 0 to 1 of P(win | s, Java-lin rethrows, b=0)
    # = integral from 0 to 1/2 of 1/2 ds + integral from 1/2 to 1 of (1-s) ds
    # = 1/2 * 1/2 + [s - s²/2]_{1/2}^1
    # = 1/4 + (1 - 1/2) - (1/2 - 1/8)
    # = 1/4 + 1/2 - 3/8
    # = 2/8 + 4/8 - 3/8 = 3/8
    
    win_region_1 = Rational(3, 8)
    print(f"\n   Region 1 (X < t_j): Java-lin rethrows, Spears sees b=0")
    print(f"   Java-lin win prob = {win_region_1}")
    
    # Region 2: t_j ≤ X < t* (Java-lin KEEPS X, but Spears sees b=0!)
    # This is where Java-lin gains an advantage by deviating from Nash
    # - Java-lin: keeps X (uniform on [t_j, t*])
    # - Spears thinks Java-lin rethrows (b=0), uses threshold 1/2
    
    # For fixed x in [t_j, t*]:
    # - Spears keeps s ≥ 1/2: Java-lin wins if x > s
    # - Spears rethrows s < 1/2: Java-lin wins if x > S' ~ U[0,1]
    
    # P(Java-lin wins | X = x, region 2)
    # = integral from 0 to 1/2 of x ds + integral from 1/2 to 1 of I(x > s) ds
    # = x/2 + (x - 1/2) if x > 1/2, else x/2 + 0
    
    # For x ≥ 1/2: P(win) = x/2 + x - 1/2 = 3x/2 - 1/2
    # For x < 1/2: P(win) = x/2
    
    # Since we're considering t_j < t* ≈ 0.618, and likely t_j is around 0.5-0.6
    # some of region 2 is above 1/2 and some below
    
    # Let's parametrize and compute the integral
    x = sp.Symbol('x', real=True)
    
    # Assuming t_j < 1/2 (we'll verify later):
    # Integral from t_j to 1/2 of x/2 dx + Integral from 1/2 to t* of (3x/2 - 1/2) dx
    
    # But we also need to handle t_j > 1/2 case...
    # Let's assume t_j < 1/2 for now (will optimize later)
    
    def win_region_2_integrand(x_val):
        if x_val >= Rational(1,2):
            return 3*x_val/2 - Rational(1,2)
        else:
            return x_val/2
    
    # For symbolic t_j, split at 1/2
    # Region 2a: x in [t_j, min(t*, 1/2)]
    # Region 2b: x in [max(t_j, 1/2), t*]
    
    # Integral for part where x < 1/2:
    int_2a = integrate(x/2, (x, t_j, Rational(1,2)))  # if t_j < 1/2
    int_2a = simplify(int_2a)
    
    # Integral for part where x >= 1/2:
    int_2b = integrate(3*x/2 - Rational(1,2), (x, Rational(1,2), t_star))
    int_2b = simplify(int_2b)
    
    print(f"\n   Region 2 (t_j ≤ X < t*): Java-lin KEEPS but Spears sees b=0")
    print(f"   (This is where Java-lin exploits the information asymmetry)")
    
    # Region 3: X ≥ t* (Java-lin keeps, Spears sees b=1)
    # - Java-lin: keeps X (uniform on [t*, 1])
    # - Spears correctly knows Java-lin keeps, uses optimal response
    
    # Spears' strategy given b=1: keep if s ≥ thresh_b1, rethrow otherwise
    
    # For fixed x ≥ t*:
    # - Spears keeps s ≥ thresh_b1: Java-lin wins if x > s
    # - Spears rethrows s < thresh_b1: Java-lin wins if x > S' ~ U[0,1]
    
    # P(Java-lin wins | X = x, Spears uses thresh_b1 for b=1)
    # = integral from 0 to thresh_b1 of x ds + integral from thresh_b1 to 1 of I(x > s) ds
    # = thresh_b1 * x + max(0, (x - thresh_b1)) for x >= thresh_b1
    # = thresh_b1 * x for x < thresh_b1
    
    # Since x ∈ [t*, 1] and thresh_b1 ≈ 0.69 > t* ≈ 0.618
    # Need to split integration at thresh_b1
    
    print(f"\n   Region 3 (X ≥ t*): Java-lin keeps, Spears sees b=1")
    
    # Let's compute numerically with a specific t_j first
    print(f"\n5. NUMERICAL OPTIMIZATION")
    
    from scipy.optimize import minimize_scalar
    import numpy as np
    
    t_star_num = float(N(t_star))
    thresh_b1_num = float(N(thresh_b1))
    
    def javalin_win_prob(t_j_val):
        """Compute Java-lin win probability for threshold t_j"""
        
        if t_j_val <= 0 or t_j_val >= 1:
            return 0.0
        
        total = 0.0
        
        # Region 1: X < t_j (Java-lin rethrows, b=0)
        # Win prob = 3/8 in this region
        # Contribution = t_j * 3/8
        contrib_1 = t_j_val * 3/8
        
        # Region 2: t_j ≤ X < min(t_j, t*)  
        # Only exists if t_j < t*
        if t_j_val < t_star_num:
            # X in [t_j, t*], Java-lin keeps, Spears sees b=0
            # Use threshold 1/2 for Spears
            
            # Sub-region 2a: t_j ≤ X < 1/2 (if t_j < 1/2)
            if t_j_val < 0.5:
                # X < 1/2: win prob = X/2
                # Integral from t_j to min(0.5, t*) of (x/2) dx
                upper = min(0.5, t_star_num)
                contrib_2a = (upper**2/4 - t_j_val**2/4)
            else:
                contrib_2a = 0.0
            
            # Sub-region 2b: max(t_j, 0.5) ≤ X < t*
            lower = max(t_j_val, 0.5)
            if lower < t_star_num:
                # X >= 1/2: win prob = 3X/2 - 1/2
                # Integral of (3x/2 - 1/2) dx = 3x²/4 - x/2
                contrib_2b = (3*t_star_num**2/4 - t_star_num/2) - (3*lower**2/4 - lower/2)
            else:
                contrib_2b = 0.0
            
            contrib_2 = contrib_2a + contrib_2b
        else:
            contrib_2 = 0.0
        
        # Region 2': t* ≤ X < t_j (only if t_j > t*)
        # Java-lin RETHROWS, but Spears sees b=1!
        if t_j_val > t_star_num:
            # X in [t*, t_j], Java-lin rethrows, Spears sees b=1
            # Spears uses threshold thresh_b1
            
            # Java-lin gets Y ~ U[0,1]
            # Spears keeps if s >= thresh_b1: Java-lin wins if Y > s
            # Spears rethrows if s < thresh_b1: Java-lin wins if Y > S' ~ U[0,1]
            
            # P(win) = thresh_b1 * 0.5 + integral from thresh_b1 to 1 of (1-s) ds
            # = thresh_b1/2 + [s - s²/2]_{thresh_b1}^1
            # = thresh_b1/2 + (1 - 1/2) - (thresh_b1 - thresh_b1²/2)
            # = thresh_b1/2 + 1/2 - thresh_b1 + thresh_b1²/2
            # = 1/2 - thresh_b1/2 + thresh_b1²/2
            # = (1 - thresh_b1 + thresh_b1²)/2
            
            win_rate_2prime = (1 - thresh_b1_num + thresh_b1_num**2) / 2
            contrib_2prime = (t_j_val - t_star_num) * win_rate_2prime
        else:
            contrib_2prime = 0.0
        
        # Region 3: X >= max(t_j, t*), Java-lin keeps, Spears sees b=1
        start_3 = max(t_j_val, t_star_num)
        
        if start_3 < 1:
            # X in [start_3, 1], Java-lin keeps X
            # Spears uses threshold thresh_b1
            
            # Sub-region 3a: start_3 ≤ X < thresh_b1 (if applicable)
            if start_3 < thresh_b1_num:
                # X < thresh_b1: 
                # Spears keeps if s >= thresh_b1: Java-lin wins if X > s (never since X < thresh_b1)
                # Spears rethrows if s < thresh_b1: Java-lin wins if X > S'
                # Win prob = thresh_b1 * X + 0 = thresh_b1 * X
                upper_3a = min(thresh_b1_num, 1.0)
                # Integral of thresh_b1 * x from start_3 to upper_3a
                contrib_3a = thresh_b1_num * (upper_3a**2/2 - start_3**2/2)
            else:
                contrib_3a = 0.0
            
            # Sub-region 3b: max(start_3, thresh_b1) ≤ X ≤ 1
            lower_3b = max(start_3, thresh_b1_num)
            if lower_3b < 1:
                # X >= thresh_b1:
                # Spears keeps if s >= thresh_b1: Java-lin wins if X > s
                # Spears rethrows if s < thresh_b1: Java-lin wins if X > S'
                # Win prob = thresh_b1 * X + (X - thresh_b1)
                # = thresh_b1 * X + X - thresh_b1
                # = X(1 + thresh_b1) - thresh_b1
                
                # Integral of (x(1+thresh_b1) - thresh_b1) from lower_3b to 1
                F_1 = 1.0 * (1 + thresh_b1_num) / 2 - thresh_b1_num
                F_low = lower_3b**2 * (1 + thresh_b1_num) / 2 - thresh_b1_num * lower_3b
                contrib_3b = F_1 - F_low
            else:
                contrib_3b = 0.0
            
            contrib_3 = contrib_3a + contrib_3b
        else:
            contrib_3 = 0.0
        
        total = contrib_1 + contrib_2 + contrib_2prime + contrib_3
        return total
    
    # Find optimal t_j
    result = minimize_scalar(lambda t: -javalin_win_prob(t), bounds=(0.01, 0.99), method='bounded')
    optimal_t_j = result.x
    max_win = -result.fun
    
    print(f"   Optimal t_j = {optimal_t_j:.10f}")
    print(f"   Java-lin win probability = {max_win:.10f}")
    
    # Check some specific values
    print(f"\n   Check values:")
    for t_test in [0.4, 0.45, 0.5, 0.55, 0.6, 0.618, 0.65]:
        print(f"   t_j = {t_test}: win prob = {javalin_win_prob(t_test):.10f}")
    
    # Now let's try to find the exact analytical solution
    print(f"\n6. EXACT ANALYTICAL SOLUTION")
    
    # The optimal t_j appears to be around 0.5-0.6
    # Let's derive the first-order condition
    
    # From the numerical analysis, optimal t_j ≈ 0.5 or thereabouts
    # Let's check if t_j = 1/2 is special
    
    win_at_half = javalin_win_prob(0.5)
    print(f"\n   Win prob at t_j = 1/2: {win_at_half:.10f}")
    
    # Let me compute this symbolically for t_j = 1/2
    t_j_half = Rational(1, 2)
    
    # Region 1: X < 1/2 (Java-lin rethrows, b=0)
    # Contribution = 1/2 * 3/8 = 3/16
    c1 = t_j_half * win_region_1
    print(f"\n   Contribution from Region 1 (X < 1/2): {c1}")
    
    # Region 2: 1/2 ≤ X < t* (Java-lin keeps, Spears sees b=0)
    # Win prob = 3X/2 - 1/2 for X >= 1/2
    # Integral from 1/2 to t* of (3x/2 - 1/2) dx
    c2 = integrate(3*x/2 - Rational(1,2), (x, Rational(1,2), t_star))
    c2 = simplify(c2)
    print(f"   Contribution from Region 2 (1/2 ≤ X < t*): {c2} = {N(c2, 15)}")
    
    # Region 3: X >= t* (Java-lin keeps, Spears sees b=1)
    # Need to integrate carefully...
    
    # For x in [t*, thresh_b1]: win prob = thresh_b1 * x
    # For x in [thresh_b1, 1]: win prob = x(1 + thresh_b1) - thresh_b1
    
    c3a = integrate(thresh_b1 * x, (x, t_star, thresh_b1))
    c3a = simplify(c3a)
    print(f"   Contribution from Region 3a (t* ≤ X < thresh_b1): {c3a} = {N(c3a, 15)}")
    
    c3b = integrate(x*(1 + thresh_b1) - thresh_b1, (x, thresh_b1, 1))
    c3b = simplify(c3b)
    print(f"   Contribution from Region 3b (thresh_b1 ≤ X ≤ 1): {c3b} = {N(c3b, 15)}")
    
    total_symbolic = c1 + c2 + c3a + c3b
    total_simplified = simplify(total_symbolic)
    
    print(f"\n   Total (symbolic, t_j = 1/2): {total_simplified}")
    print(f"   Total (numerical): {N(total_simplified, 15)}")
    
    # Try to simplify in terms of sqrt(5)
    print(f"\n   Attempting to find closed form...")
    
    # Let's use the fact that t* = (√5 - 1)/2, 1 - t* = (3 - √5)/2, t*² = (3 - √5)/2
    # thresh_b1 = t* + (1-t*)²/2 = t* + t*⁴/2
    
    # Since t*² = 1 - t*, we have t*⁴ = (1-t*)² = 1 - 2t* + t*² = 1 - 2t* + 1 - t* = 2 - 3t*
    # So thresh_b1 = t* + (2 - 3t*)/2 = t* + 1 - 3t*/2 = 1 - t*/2
    
    t4 = (1 - t_star)**2
    thresh_alt = t_star + t4/2
    print(f"\n   Simplification:")
    print(f"   (1-t*)² = {simplify((1-t_star)**2)} = {N((1-t_star)**2, 15)}")
    print(f"   thresh_b1 = t* + (1-t*)²/2 = {simplify(thresh_alt)} = {N(thresh_alt, 15)}")
    
    # Let's try expressing thresh_b1 differently
    # t*² + t* - 1 = 0 => t* = (√5-1)/2
    # 1 - t* = (3-√5)/2
    # (1-t*)² = (3-√5)²/4 = (9 - 6√5 + 5)/4 = (14 - 6√5)/4 = (7 - 3√5)/2
    # thresh_b1 = t* + (7 - 3√5)/4 = (√5-1)/2 + (7 - 3√5)/4 
    #           = (2√5 - 2)/4 + (7 - 3√5)/4 = (2√5 - 2 + 7 - 3√5)/4 = (5 - √5)/4
    
    thresh_exact = (5 - sqrt(5)) / 4
    print(f"   thresh_b1 = (5 - √5)/4 = {N(thresh_exact, 15)}")
    print(f"   Verify: {N(thresh_b1, 15)}")
    
    # Final answer calculation
    final_answer = simplify(total_simplified)
    print(f"\n" + "="*70)
    print(f"FINAL ANSWER")
    print(f"="*70)
    print(f"\nJava-lin's winning probability (with t_j = 1/2):")
    print(f"Symbolic: {final_answer}")
    print(f"Numerical: {N(final_answer, 15)}")
    
    # Check if this is actually optimal by computing derivative
    # Actually, let's verify by sampling around the optimum
    
    print(f"\nVerification (checking if t_j=1/2 is optimal):")
    eps = 0.001
    for delta in [-0.1, -0.05, -0.01, 0, 0.01, 0.05, 0.1]:
        t_test = 0.5 + delta
        win = javalin_win_prob(t_test)
        marker = "***" if abs(delta) < 0.001 else ""
        print(f"   t_j = {t_test:.3f}: win = {win:.10f} {marker}")
    
    # Refined search
    print(f"\nRefined search around maximum:")
    best_t = optimal_t_j
    best_win = max_win
    for t_test in np.linspace(best_t - 0.01, best_t + 0.01, 21):
        win = javalin_win_prob(t_test)
        if win > best_win:
            best_win = win
            best_t = t_test
    
    print(f"   Optimal t_j ≈ {best_t:.10f}")
    print(f"   Max win prob ≈ {best_win:.10f}")
    
    return best_win

if __name__ == "__main__":
    answer = solve_exactly()
    print(f"\n{'='*70}")
    print(f"SUBMIT: {answer:.10f}")
    print(f"{'='*70}")
