"""
Jane Street Puzzle: Robot Javelin (December 2024)
==================================================

Problem Summary:
- Two robots compete in javelin throwing
- Each robot's throw distance is drawn uniformly from [0, 1]
- After first throw, each robot can keep or rethrow (must keep second throw)
- Robot with larger final distance wins

The twist:
- Spears Robot can learn if opponent's first throw was above/below threshold d
- Spears chooses d to maximize their winning probability
- Spears assumes Java-lin uses Nash equilibrium strategy
- We need to find Java-lin's optimal winning probability when Java-lin knows about 
  Spears' cheating and adjusts strategy accordingly

Mathematical Analysis:
======================

First, let's establish the Nash equilibrium for the fair game.

In the fair game, each player uses a threshold strategy: keep the first throw if and
only if it exceeds some threshold t.

For the symmetric Nash equilibrium, both players use the same threshold t*.

If a player throws x and their opponent uses threshold t:
- Opponent keeps first throw with prob (1-t), getting uniform[t,1]
- Opponent rethrows with prob t, getting uniform[0,1]

P(win | keep x, opponent uses t) = 
  (1-t) * P(x > U[t,1]) + t * P(x > U[0,1])
  = (1-t) * max(0, (x-t)/(1-t)) + t * x
  = max(0, x-t) + t*x  for x >= t: (x-t) + t*x = x - t + tx
  = x - t + tx when x >= t
  = tx when x < t

P(win | rethrow, opponent uses t) = 
  (1-t) * P(U[0,1] > U[t,1]) + t * P(U[0,1] > U[0,1])
  = (1-t) * integral over y from 0 to 1: P(y > U[t,1]) dy
  + t * 0.5

  P(y > U[t,1]) = max(0, (y-t)/(1-t)) for y in [0,1]
  integral = integral from t to 1 of (y-t)/(1-t) dy = (1-t)/2
  
So: P(win | rethrow) = (1-t) * (1-t)/2 + t * 0.5 = (1-t)^2/2 + t/2

At equilibrium, player is indifferent at threshold:
Expected value of keeping = Expected value of rethrowing at x = t*

Keeping at t*: t* - t* + t* * t* = t*^2 (using the formula x - t + tx at x = t)
Wait, let me recalculate...

Actually, I need to be more careful. Let me redo this calculation.
"""

import numpy as np
from scipy.optimize import minimize_scalar, brentq
from scipy.integrate import dblquad, quad
from fractions import Fraction

def compute_nash_equilibrium():
    """
    Compute the Nash equilibrium threshold for the fair game.
    
    In the fair game, each player uses a threshold strategy: keep throw if > t.
    At Nash equilibrium with symmetric threshold t*:
    
    If you throw x and opponent uses threshold t:
    - If opponent keeps (first throw > t): opponent has U[t,1], you win if your throw > theirs
    - If opponent rethrows: opponent has U[0,1], you win if your throw > theirs
    
    P(win | keep throw x, opponent uses t) = 
      P(opp keeps) * P(x > U[t,1]) + P(opp rethrows) * P(x > U[0,1])
    = (1-t) * max(0, (x-t)/(1-t)) + t * x
    
    For x >= t: = (x-t) + t*x = x(1+t) - t
    For x < t:  = t*x
    
    P(win | rethrow, opponent uses t) = E[P(win | throw Y)] where Y ~ U[0,1]
    = integral from 0 to 1 of P(win | keep y) dy
    = integral from 0 to t of t*y dy + integral from t to 1 of (y(1+t) - t) dy
    = t * [y^2/2]_0^t + [(y^2(1+t)/2 - ty)]_t^1
    = t * t^2/2 + [(1+t)/2 - t - (t^2(1+t)/2 - t^2)]
    = t^3/2 + (1+t)/2 - t - t^2(1+t)/2 + t^2
    = t^3/2 + (1+t)/2 - t + t^2 - t^2(1+t)/2
    = t^3/2 + (1+t)/2 - t + t^2(1 - (1+t)/2)
    = t^3/2 + (1+t)/2 - t + t^2(1-t)/2
    = t^3/2 + (1+t)/2 - t + (t^2 - t^3)/2
    = (1+t)/2 - t + t^2/2
    = 1/2 + t/2 - t + t^2/2
    = 1/2 - t/2 + t^2/2
    = (1 - t + t^2)/2
    
    At Nash equilibrium, you're indifferent between keeping and rethrowing at x = t:
    Value of keeping at t = Value of rethrowing
    t(1+t) - t = (1 - t + t^2)/2
    t + t^2 - t = (1 - t + t^2)/2
    t^2 = (1 - t + t^2)/2
    2t^2 = 1 - t + t^2
    t^2 + t - 1 = 0
    t = (-1 + sqrt(5)) / 2 = golden ratio - 1 ≈ 0.618
    
    Actually wait, let me check: t^2 = (1 - t + t^2)/2
    If t^2 + t - 1 = 0, then t^2 = 1 - t, so t^2 = 1 - t
    Check: (1 - t + t^2)/2 = (1 - t + 1 - t)/2 = (2 - 2t)/2 = 1 - t = t^2 ✓
    """
    # Golden ratio minus 1
    t_star = (-1 + np.sqrt(5)) / 2
    return t_star

def win_prob_keep(x, opp_threshold):
    """
    Probability of winning if we keep throw x, opponent uses threshold strategy with opp_threshold.
    """
    t = opp_threshold
    if x >= t:
        # P(win) = (1-t) * (x-t)/(1-t) + t * x = (x-t) + t*x = x(1+t) - t
        return x * (1 + t) - t
    else:
        # P(win) = 0 * (1-t) + t * x = t * x
        return t * x

def win_prob_rethrow(opp_threshold):
    """
    Probability of winning if we rethrow, opponent uses threshold strategy with opp_threshold.
    """
    t = opp_threshold
    return (1 - t + t**2) / 2

def analyze_spears_optimal_threshold():
    """
    Spears Robot gets to see if Java-lin's first throw is above or below threshold d.
    Spears assumes Java-lin uses Nash equilibrium (threshold t*).
    
    Spears optimal strategy:
    - If info is "Java-lin first throw < d": Spears knows Java-lin will rethrow (since d <= t*)
      or if d > t*, Spears knows Java-lin got a weak throw
    - If info is "Java-lin first throw >= d": Spears knows Java-lin keeps if throw >= t*
    
    Let's think about what threshold d Spears should choose.
    
    Case 1: d <= t* (Nash threshold)
    - If Java-lin's throw X < d: Java-lin will rethrow (X < d <= t*)
      Spears knows Java-lin rethrowing, final is U[0,1]
    - If Java-lin's throw X >= d:
      - If X >= t*: Java-lin keeps X (final is uniform in [t*,1] given X > t*)
      - If d <= X < t*: Java-lin rethrows (final is U[0,1])
    
    Case 2: d > t*
    - If Java-lin's throw X < d:
      - If X < t*: Java-lin rethrows
      - If t* <= X < d: Java-lin keeps X
    - If X >= d (implies X >= t* since d > t*): Java-lin keeps X
    
    This is getting complex. Let me think about Spears' optimal strategy given the bit of info.
    
    Spears sees bit b = 1{X >= d} where X is Java-lin's first throw.
    Spears must decide: keep first throw S or rethrow?
    
    Given Spears first throw s and bit b:
    - If b = 0 (X < d): Java-lin's final throw depends on d vs t*
    - If b = 1 (X >= d): Java-lin's final depends on d vs t*
    
    Let me think of this from Spears' perspective...
    """
    t_star = compute_nash_equilibrium()
    print(f"Nash equilibrium threshold t* = {t_star:.10f}")
    print(f"t* = (√5 - 1)/2 = 1/φ (inverse golden ratio)")
    
    return t_star

def spears_win_prob_given_strategy(d, t_star):
    """
    Compute Spears' winning probability when:
    - Spears uses threshold d for information
    - Java-lin plays Nash equilibrium (threshold t*)
    - Spears plays optimally given the information
    
    Java-lin's strategy (Nash): keep if first throw >= t*
    
    Spears sees: b = 1{Java-lin's first throw >= d}
    
    Given Spears' first throw s and bit b, Spears chooses whether to keep or rethrow.
    
    Analysis of Java-lin's final throw distribution:
    - If X >= t*: Java-lin keeps, final = X ~ U[t*, 1]
    - If X < t*: Java-lin rethrows, final = Y ~ U[0, 1]
    
    What Spears learns from bit b:
    - If b=0 (X < d): 
        - If d <= t*: X < d <= t*, so Java-lin rethrows. Final ~ U[0,1]
        - If d > t*: X < d, could be X < t* (rethrow) or t* <= X < d (keep)
    - If b=1 (X >= d):
        - If d <= t*: X >= d, could be d <= X < t* (rethrow) or X >= t* (keep)
        - If d > t* (implies d > t*): X >= d > t*, Java-lin keeps. Final ~ U[d,1]
    
    Let's consider d <= t* first (likely optimal):
    
    Given b=0 (X < d, so X < t*, Java-lin rethrows):
    - Java-lin's final ~ U[0, 1]
    - Spears with throw s should keep if s > expected win from rethrow
    - Keeping gives win prob = s
    - Rethrowing gives win prob = 0.5
    - So Spears keeps if s > 0.5, rethrows otherwise
    
    Given b=1 (X >= d):
    - X ~ U[d, 1] (conditional on X >= d)
    - Java-lin keeps if X >= t*, rethrows if X < t*
    - P(Java-lin keeps | X >= d) = P(X >= t* | X >= d) = (1-t*)/(1-d) if d < t*, else 1
    - P(Java-lin rethrows | X >= d) = P(X < t* | X >= d) = (t*-d)/(1-d) if d < t*, else 0
    
    So for d <= t*, given b=1:
    - With prob (1-t*)/(1-d): Java-lin keeps, final ~ U[t*, 1]
    - With prob (t*-d)/(1-d): Java-lin rethrows, final ~ U[0, 1]
    
    For Spears with throw s, P(win | keep s, b=1):
    = (1-t*)/(1-d) * P(s > U[t*,1]) + (t*-d)/(1-d) * P(s > U[0,1])
    = (1-t*)/(1-d) * max(0, (s-t*)/(1-t*)) + (t*-d)/(1-d) * s
    
    For s >= t*: = (1-t*)/(1-d) * (s-t*)/(1-t*) + (t*-d)/(1-d) * s
               = (s-t*)/(1-d) + (t*-d)s/(1-d)
               = (s - t* + (t*-d)s)/(1-d)
               = (s - t* + t*s - ds)/(1-d)
               = (s(1 + t* - d) - t*)/(1-d)
    
    For s < t*: = (t*-d)s/(1-d)
    
    P(win | rethrow, b=1):
    = integral over s' from 0 to 1 of P(win | keep s', b=1) ds'
    = integral from 0 to t* of (t*-d)s'/(1-d) ds' 
      + integral from t* to 1 of (s'(1+t*-d) - t*)/(1-d) ds'
    
    Let me compute this numerically first.
    """
    
    if d <= t_star:
        # Case: d <= t*
        
        # P(b=0) = d, P(b=1) = 1-d
        
        # Given b=0: Java-lin definitely rethrows, final ~ U[0,1]
        # Spears optimal: keep if s >= 0.5, rethrow if s < 0.5
        # Win prob = integral from 0 to 0.5 of 0.5 ds + integral from 0.5 to 1 of s ds
        #          = 0.5 * 0.5 + [s^2/2]_{0.5}^1 = 0.25 + 0.5 - 0.125 = 0.625
        win_given_b0 = 0.625
        
        # Given b=1: Java-lin first throw X ~ U[d,1]/(1-d)
        # Java-lin keeps if X >= t*, rethrows otherwise
        p_javalin_keeps = (1 - t_star) / (1 - d)
        p_javalin_rethrows = (t_star - d) / (1 - d)
        
        # We need to compute Spears' expected win prob with optimal strategy
        # For each Spears first throw s, compute P(win | keep s, b=1) and compare to P(win | rethrow, b=1)
        
        def p_win_keep_s_b1(s):
            # Java-lin's distribution given b=1:
            # With p_javalin_keeps: Java-lin keeps, has throw ~ U[t*, 1] (but actually has exact value X)
            # Wait, Java-lin has exact throw X, not uniform. Let me reconsider.
            
            # Given b=1 (X >= d), X is uniform on [d, 1]
            # If X >= t*: Java-lin keeps X as final
            # If X < t* (i.e., d <= X < t*): Java-lin rethrows, final ~ U[0,1]
            
            # P(Spears wins | Spears keeps s, b=1, Java-lin's strategy)
            # = P(s > Java-lin's final | b=1)
            # = P(X >= t*, s > X | X >= d) + P(X < t*, s > Y | X >= d) where Y ~ U[0,1]
            # = P(max(t*,d) <= X < s) / (1-d) + P(d <= X < t*) / (1-d) * s   [for s > t*]
            # = (min(s,1) - t*) / (1-d) + (t* - d) / (1-d) * s    [for s > t*]
            
            # For s <= t*:
            # = 0 + (t* - d) / (1-d) * s
            
            if s >= t_star:
                return (s - t_star) / (1 - d) + (t_star - d) / (1 - d) * s
            else:
                return (t_star - d) / (1 - d) * s
        
        def p_win_rethrow_b1():
            # P(win | rethrow, b=1) = E[p_win_keep_s_b1(S)] where S ~ U[0,1]
            result, _ = quad(p_win_keep_s_b1, 0, 1)
            return result
        
        rethrow_value_b1 = p_win_rethrow_b1()
        
        # Now find optimal threshold for Spears given b=1
        # Spears keeps if p_win_keep_s_b1(s) >= rethrow_value_b1
        
        # For s >= t*: (s - t*)/(1-d) + (t*-d)s/(1-d) = (s - t* + (t*-d)s)/(1-d)
        #            = (s(1 + t* - d) - t*) / (1-d)
        # Set equal to rethrow_value_b1:
        # s(1 + t* - d) - t* = rethrow_value_b1 * (1-d)
        # s = (t* + rethrow_value_b1 * (1-d)) / (1 + t* - d)
        
        threshold_candidate = (t_star + rethrow_value_b1 * (1 - d)) / (1 + t_star - d)
        
        # Check if this is above t* (where our formula applies)
        if threshold_candidate >= t_star:
            spears_threshold_b1 = threshold_candidate
        else:
            # p_win_keep_s increases with s, so if threshold < t*, need to check at t*
            # For s < t*: p_win_keep_s = (t*-d)s/(1-d), which is less than rethrow_value at s=t* 
            # This means spears should always rethrow for s < t*, and check for s >= t*
            # But if threshold < t*, p_win_keep at t* might be less than rethrow
            # In that case, always rethrow
            if p_win_keep_s_b1(t_star) < rethrow_value_b1:
                spears_threshold_b1 = 1.0  # always rethrow
            else:
                spears_threshold_b1 = threshold_candidate
        
        # Compute expected win for Spears given b=1 with optimal play
        def spears_win_b1():
            # Spears keeps if s >= spears_threshold_b1, else rethrows
            t_s = min(max(spears_threshold_b1, 0), 1)
            
            # Win prob = P(s < t_s) * rethrow_value_b1 + integral from t_s to 1 of p_win_keep_s_b1(s) ds
            keep_win, _ = quad(p_win_keep_s_b1, t_s, 1)
            return t_s * rethrow_value_b1 + keep_win
        
        win_given_b1 = spears_win_b1()
        
        # Overall Spears win prob
        prob_b0 = d
        prob_b1 = 1 - d
        
        spears_total_win_prob = prob_b0 * win_given_b0 + prob_b1 * win_given_b1
        return spears_total_win_prob
    
    else:
        # Case: d > t*
        # This case is more complex but likely suboptimal for Spears
        # b=0 means X < d, which could include X >= t* (Java-lin keeps) or X < t* (Java-lin rethrows)
        # b=1 means X >= d > t*, so Java-lin definitely keeps, final ~ U[d, 1]
        
        prob_b0 = d
        prob_b1 = 1 - d
        
        # Given b=1 (X >= d > t*): Java-lin keeps X ~ U[d,1]
        # Spears with throw s: P(win|keep s) = max(0, (s-d)/(1-d))
        # P(win|rethrow) = integral from 0 to 1 of max(0, (s'-d)/(1-d)) ds' = (1-d)/2
        
        rethrow_value_b1 = (1 - d) / 2
        # keep if s >= d and (s-d)/(1-d) >= (1-d)/2
        # s - d >= (1-d)^2/2
        # s >= d + (1-d)^2/2
        threshold_b1 = d + (1 - d)**2 / 2
        
        # Win given b=1 with optimal play
        if threshold_b1 <= d:
            win_given_b1 = quad(lambda s: (s-d)/(1-d), d, 1)[0]
        elif threshold_b1 >= 1:
            win_given_b1 = rethrow_value_b1
        else:
            win_given_b1 = threshold_b1 * rethrow_value_b1 + quad(lambda s: (s-d)/(1-d), threshold_b1, 1)[0]
        
        # Given b=0 (X < d):
        # X ~ U[0,d]/d
        # If X < t*: Java-lin rethrows (prob t*/d)
        # If t* <= X < d: Java-lin keeps X (prob (d-t*)/d)
        
        p_rethrow_given_b0 = t_star / d
        p_keep_given_b0 = (d - t_star) / d
        
        # Spears with throw s, P(win|keep s, b=0):
        # = p_rethrow_given_b0 * s + p_keep_given_b0 * P(s > X | t* <= X < d)
        # = (t*/d) * s + ((d-t*)/d) * (s - t*)/(d - t*) if s > t*, else
        # = (t*/d) * s + 0 if s < t*
        
        def p_win_keep_s_b0(s):
            if s >= d:
                return t_star/d * s + (d - t_star)/d * (s - t_star)/(d - t_star)
            elif s >= t_star:
                return t_star/d * s + (d - t_star)/d * (s - t_star)/(d - t_star)
            else:
                return t_star/d * s
        
        rethrow_value_b0, _ = quad(p_win_keep_s_b0, 0, 1)
        
        # Find optimal threshold for b=0
        # This is more complex, compute numerically
        def find_threshold_b0():
            for t in np.linspace(0, 1, 1000):
                if p_win_keep_s_b0(t) >= rethrow_value_b0:
                    return t
            return 1.0
        
        threshold_b0 = find_threshold_b0()
        
        # Win given b=0 with optimal play
        if threshold_b0 >= 1:
            win_given_b0 = rethrow_value_b0
        else:
            win_given_b0 = threshold_b0 * rethrow_value_b0 + quad(p_win_keep_s_b0, threshold_b0, 1)[0]
        
        spears_total_win_prob = prob_b0 * win_given_b0 + prob_b1 * win_given_b1
        return spears_total_win_prob


def find_spears_optimal_d():
    """
    Find the threshold d that maximizes Spears' winning probability.
    """
    t_star = compute_nash_equilibrium()
    
    result = minimize_scalar(
        lambda d: -spears_win_prob_given_strategy(d, t_star),
        bounds=(0, 1),
        method='bounded'
    )
    
    optimal_d = result.x
    max_win_prob = -result.fun
    
    return optimal_d, max_win_prob


def compute_javalin_counter_strategy():
    """
    Now Java-lin knows about Spears' cheating and wants to counter.
    
    Key insight: Spears is using a fixed d (optimal against Nash equilibrium).
    Java-lin can adjust its threshold to minimize Spears' advantage.
    
    Let's find Java-lin's optimal counter-strategy.
    """
    t_star = compute_nash_equilibrium()
    optimal_d, spears_max_win = find_spears_optimal_d()
    
    print(f"\n=== Spears' Strategy Analysis ===")
    print(f"Spears optimal threshold d = {optimal_d:.10f}")
    print(f"Spears win prob (vs Nash Java-lin) = {spears_max_win:.10f}")
    print(f"Java-lin win prob if using Nash = {1 - spears_max_win:.10f}")
    
    return optimal_d, spears_max_win, t_star


def javalin_win_prob_with_threshold(javalin_threshold, spears_d, t_star):
    """
    Compute Java-lin's winning probability when:
    - Java-lin uses threshold javalin_threshold (keep if >= this)
    - Spears uses threshold d for information
    - Spears plays as if Java-lin uses Nash equilibrium t* (doesn't adapt to Java-lin's change)
    
    This is key: Spears doesn't know Java-lin has changed strategy.
    """
    t_j = javalin_threshold  # Java-lin's threshold
    d = spears_d  # Spears' information threshold
    
    # Java-lin's strategy: keep if first throw >= t_j, rethrow otherwise
    
    # We need to compute for each case, what's the probability Java-lin wins
    
    # Spears sees: b = 1{Java-lin's first throw >= d}
    # But Java-lin now uses t_j instead of t*
    
    # The key insight: Spears' DECISION RULE was optimized for Nash equilibrium t*
    # Spears doesn't know Java-lin changed to t_j
    
    # Let's think about what Spears does based on the bit:
    # Spears has developed thresholds (from optimize vs Nash):
    # - Given b=0: use threshold 0.5 (keep if s >= 0.5)
    # - Given b=1: use some threshold we computed earlier
    
    # But Java-lin's actual behavior is different from what Spears expects!
    
    # Let's compute this carefully.
    
    # Case Analysis:
    # Java-lin first throw X ~ U[0,1]
    # - If X >= t_j: Java-lin keeps X (final = X)
    # - If X < t_j: Java-lin rethrows (final = Y ~ U[0,1])
    
    # Spears sees b = 1{X >= d}
    
    # Subcase 1: X < d (b=0)
    #   Spears thinks: "Java-lin definitely rethrowing" (if d <= t*) or mixed
    #   Spears uses response optimized for Nash equilibrium
    #   
    #   Actually: 
    #   - If X < t_j: Java-lin indeed rethrows
    #   - If X >= t_j (but X < d): Java-lin keeps X
    
    # This is getting complex. Let me compute numerically by integration.
    
    def integrand_javalin_wins(x, s):
        """
        Compute P(Java-lin wins | Java-lin first throw x, Spears first throw s)
        accounting for Java-lin's actual strategy (threshold t_j) and Spears' 
        fixed response to the bit information.
        """
        # Spears sees bit b = 1{x >= d}
        b = 1 if x >= d else 0
        
        # Spears' response (optimized for Nash, not adaptive)
        # We need to use Spears' precomputed strategy
        # Given b, Spears has a threshold for keeping/rethrowing
        
        # This requires knowing Spears' thresholds, which depend on d
        # Let me compute them
        pass
    
    # Actually, let me think about this differently.
    # 
    # The key realization is that Spears optimized their bit-threshold d and response strategy
    # assuming Java-lin plays Nash equilibrium with threshold t*.
    # 
    # If Java-lin changes to threshold t_j, Spears doesn't adapt.
    # We need to compute Java-lin's win probability under this scenario.
    
    # For d <= t* (the relevant case):
    # Spears' strategy given b=0: keep if s >= 0.5
    # Spears' strategy given b=1: keep if s >= some_threshold
    
    # First, let's recompute Spears' thresholds for given d (against Nash)
    
    if d <= t_star:
        # Spears' threshold given b=0: 0.5 (because against Nash, b=0 => Java-lin rethrows => final ~ U[0,1])
        spears_threshold_b0 = 0.5
        
        # Spears' threshold given b=1: need to recompute based on d
        # Given b=1, Spears expected Java-lin:
        # - keeps with prob (1-t*)/(1-d), final ~ U[t*, 1]
        # - rethrows with prob (t*-d)/(1-d), final ~ U[0,1]
        p_javalin_keeps_expected = (1 - t_star) / (1 - d) if d < 1 else 0
        p_javalin_rethrows_expected = (t_star - d) / (1 - d) if d < 1 else 1
        
        def p_win_keep_s_b1_expected(s):
            """What Spears EXPECTS to get by keeping s given b=1 (based on Nash assumption)"""
            if s >= t_star:
                return (s - t_star) / (1 - d) + (t_star - d) / (1 - d) * s
            else:
                return (t_star - d) / (1 - d) * s
        
        rethrow_value_b1_expected, _ = quad(p_win_keep_s_b1_expected, 0, 1)
        
        # Spears' threshold given b=1 (where expected keep value = expected rethrow value)
        # For s >= t*: (s - t*)/(1-d) + (t*-d)s/(1-d) = (s(1+t*-d) - t*)/(1-d)
        # Set = rethrow_value_b1_expected:
        threshold_candidate = (t_star + rethrow_value_b1_expected * (1 - d)) / (1 + t_star - d)
        
        if threshold_candidate >= t_star:
            spears_threshold_b1 = threshold_candidate
        elif p_win_keep_s_b1_expected(t_star) >= rethrow_value_b1_expected:
            spears_threshold_b1 = threshold_candidate
        else:
            spears_threshold_b1 = 1.0  # always rethrow
        
        spears_threshold_b1 = max(0, min(1, spears_threshold_b1))
        
    else:
        # For d > t* (less likely to be optimal, but let's handle it)
        spears_threshold_b0 = 0.5  # Simplified
        spears_threshold_b1 = 0.5  # Simplified
    
    # Now compute Java-lin's actual win probability with threshold t_j
    # Java-lin keeps if X >= t_j, rethrows if X < t_j
    # Spears sees b = 1{X >= d} and responds with thresholds computed above
    
    # We integrate over all (X, S) pairs
    
    def compute_pair_outcome(x, s):
        """
        Given Java-lin first throw x and Spears first throw s,
        compute P(Java-lin wins) considering strategies and possible rethrows.
        
        Returns: P(Java-lin wins | x, s)
        """
        b = 1 if x >= d else 0
        spears_threshold = spears_threshold_b1 if b == 1 else spears_threshold_b0
        
        # Determine final throws
        javalin_keeps = (x >= t_j)
        spears_keeps = (s >= spears_threshold)
        
        if javalin_keeps and spears_keeps:
            # Both keep, compare first throws
            return 1.0 if x > s else 0.0
        elif javalin_keeps and not spears_keeps:
            # Java-lin keeps x, Spears rethrows to S' ~ U[0,1]
            # P(x > S') = x
            return x
        elif not javalin_keeps and spears_keeps:
            # Java-lin rethrows to X' ~ U[0,1], Spears keeps s
            # P(X' > s) = 1 - s
            return 1 - s
        else:
            # Both rethrow, each gets U[0,1]
            # P(X' > S') = 0.5
            return 0.5
    
    # Integrate over x and s, both in [0, 1]
    result, error = dblquad(compute_pair_outcome, 0, 1, 0, 1)
    
    return result


def find_javalin_optimal_counter():
    """
    Find Java-lin's optimal threshold to maximize win probability.
    """
    t_star = compute_nash_equilibrium()
    spears_d, spears_max_win, _ = compute_javalin_counter_strategy()
    
    # Search for optimal Java-lin threshold
    result = minimize_scalar(
        lambda t: -javalin_win_prob_with_threshold(t, spears_d, t_star),
        bounds=(0, 1),
        method='bounded'
    )
    
    optimal_t_j = result.x
    max_javalin_win = -result.fun
    
    print(f"\n=== Java-lin's Counter-Strategy ===")
    print(f"Java-lin optimal threshold = {optimal_t_j:.10f}")
    print(f"Java-lin win probability = {max_javalin_win:.10f}")
    
    return optimal_t_j, max_javalin_win


def exact_solution():
    """
    Attempt to find exact closed-form solution.
    
    Based on the numerical analysis, derive the exact answer.
    """
    from fractions import Fraction
    import sympy as sp
    
    print("\n" + "="*60)
    print("EXACT SOLUTION ANALYSIS")
    print("="*60)
    
    # First, let's verify the Nash equilibrium
    t_star = sp.Rational(1, 2) * (-1 + sp.sqrt(5))  # golden ratio - 1
    print(f"\nNash equilibrium t* = (√5 - 1)/2 = {float(t_star):.10f}")
    
    # From numerical analysis, let's see if d = t* is optimal for Spears
    # This would mean Spears sets their threshold at the Nash equilibrium value
    
    # If d = t*, then:
    # b=0 means X < t*, Java-lin definitely rethrows
    # b=1 means X >= t*, Java-lin definitely keeps with X ~ U[t*, 1]
    
    # This perfectly separates the two cases!
    
    d = t_star  # Hypothesis: Spears optimal d = t*
    
    print(f"\nHypothesis: Spears optimal d = t* = {float(d):.10f}")
    
    # Given b=0: Java-lin rethrows, final ~ U[0,1]
    # Spears optimal: keep if s >= 0.5
    # Win prob = 0.625 (as computed before)
    win_b0 = sp.Rational(5, 8)
    print(f"Spears win prob given b=0: {win_b0} = {float(win_b0)}")
    
    # Given b=1: Java-lin keeps X ~ U[t*, 1]
    # Spears with throw s: P(win|keep s) = max(0, (s-t*)/(1-t*))
    # P(win|rethrow) = integral of max(0, (s'-t*)/(1-t*)) ds' from 0 to 1
    #                = integral from t* to 1 of (s'-t*)/(1-t*) ds'
    #                = (1-t*)/2
    # For t* = (√5-1)/2, 1-t* = (3-√5)/2
    # So rethrow value = (3-√5)/4
    
    rethrow_b1 = (1 - t_star) / 2
    print(f"Spears rethrow value given b=1: {sp.simplify(rethrow_b1)} = {float(rethrow_b1):.10f}")
    
    # Spears keeps if (s-t*)/(1-t*) >= rethrow_b1 and s >= t*
    # s - t* >= rethrow_b1 * (1-t*)
    # s >= t* + (1-t*)^2/2
    # s >= t* + (1-t*)^2/2
    
    spears_thresh_b1 = t_star + (1 - t_star)**2 / 2
    spears_thresh_b1_simplified = sp.simplify(spears_thresh_b1)
    print(f"Spears threshold given b=1: {spears_thresh_b1_simplified} = {float(spears_thresh_b1):.10f}")
    
    # Win prob given b=1 with optimal play:
    # = P(s < thresh) * rethrow_b1 + integral from thresh to 1 of (s-t*)/(1-t*) ds
    
    thresh = spears_thresh_b1
    s = sp.Symbol('s')
    
    # Integral of (s-t*)/(1-t*) from thresh to 1
    integrand = (s - t_star) / (1 - t_star)
    integral_part = sp.integrate(integrand, (s, thresh, 1))
    integral_part_simplified = sp.simplify(integral_part)
    
    win_b1 = thresh * rethrow_b1 + integral_part_simplified
    win_b1_simplified = sp.simplify(win_b1)
    
    print(f"Spears win prob given b=1: {sp.nsimplify(win_b1_simplified, rational=False)} = {float(win_b1):.10f}")
    
    # Overall Spears win prob when d = t*
    # P(b=0) = t*, P(b=1) = 1-t*
    overall_spears_win = t_star * win_b0 + (1 - t_star) * win_b1
    overall_simplified = sp.simplify(overall_spears_win)
    
    print(f"\nSpears overall win prob (d=t*): {sp.nsimplify(overall_simplified, rational=False)} = {float(overall_spears_win):.10f}")
    print(f"Java-lin win prob (Nash strategy): {float(1 - overall_spears_win):.10f}")
    
    return float(1 - overall_spears_win)


def main():
    """
    Main solution for Robot Javelin puzzle.
    """
    print("="*60)
    print("JANE STREET PUZZLE: ROBOT JAVELIN")
    print("="*60)
    
    # Step 1: Compute Nash equilibrium
    t_star = compute_nash_equilibrium()
    print(f"\nStep 1: Nash Equilibrium")
    print(f"t* = (√5 - 1)/2 ≈ {t_star:.10f}")
    print(f"This is the golden ratio minus 1, or 1/φ = φ - 1")
    
    # Step 2: Analyze Spears' optimal cheating strategy
    print(f"\nStep 2: Spears' Optimal Cheating")
    optimal_d, spears_win = find_spears_optimal_d()
    print(f"Optimal threshold d = {optimal_d:.10f}")
    print(f"Spears win prob = {spears_win:.10f}")
    
    # Step 3: Find Java-lin's optimal counter-strategy
    print(f"\nStep 3: Java-lin's Counter-Strategy")
    optimal_t_j, javalin_win = find_javalin_optimal_counter()
    
    # Step 4: Exact solution
    exact_javalin_win = exact_solution()
    
    # Final answer
    print("\n" + "="*60)
    print("FINAL ANSWER")
    print("="*60)
    print(f"Java-lin's optimal winning probability: {javalin_win:.10f}")
    
    return javalin_win


if __name__ == "__main__":
    main()
