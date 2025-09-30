const API_BASE_URL = "/api";

export const listContracts = async () => {
  const response = await fetch(`${API_BASE_URL}/contracts`);
  if (!response.ok) {
    throw new Error("Failed to load contracts");
  }
  return response.json();
};
