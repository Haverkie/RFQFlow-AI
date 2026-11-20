import { describe, it, expect } from 'vitest';

describe('Frontend Financial Display & Currency Formatting', () => {
  it('formats Indian Rupees currency correctly with commas', () => {
    const val = 65161.0;
    const formatted = val.toLocaleString('en-IN', { minimumFractionDigits: 2 });
    expect(formatted).toBe('65,161.00');
  });

  it('formats large enterprise totals properly', () => {
    const val = 1250000.5;
    const formatted = val.toLocaleString('en-IN', { minimumFractionDigits: 2 });
    expect(formatted).toBe('12,50,000.50');
  });

  it('handles zero cleanly', () => {
    const val = 0;
    const formatted = val.toLocaleString('en-IN', { minimumFractionDigits: 2 });
    expect(formatted).toBe('0.00');
  });
});
