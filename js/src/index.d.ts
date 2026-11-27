export type Amount = number | string | bigint;
export type Lang = 'en' | 'hi';

export function amountToWords(amount: Amount, opts?: { lang?: Lang; currency?: boolean; only?: boolean; zeroRupees?: boolean }): string;
export function numberToWords(n: number | bigint, lang?: Lang): string;
export function formatINR(amount: Amount, opts?: { decimals?: number; symbol?: boolean }): string;
export function groupIndian(digits: string): string;
export function shortForm(amount: Amount, opts?: { decimals?: number; style?: 'short' | 'long' | 'hi' }): string;
export function parseShort(text: string): string;
