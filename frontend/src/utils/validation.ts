export function isValidDiplomaNumber(value: string): boolean {
  return /^[A-Z]{2}\s\d{7}$/.test(value);
}

export function isValidHash(value: string): boolean {
  return /^0x[a-fA-F0-9]{64}$/.test(value);
}

export function formatDiplomaNumber(value: string): string {
  const cleaned = value.replace(/[^a-zA-Z0-9]/g, "").toUpperCase();
  if (cleaned.length <= 2) return cleaned;
  return `${cleaned.slice(0, 2)} ${cleaned.slice(2, 9)}`;
}
