// Typed client for the optional enquiry server in app.py.
export interface Enquiry {
  ref: string;
  name: string;
  email: string;
  brief: string;
  website?: string; // spam trap, leave empty
}

export async function sendEnquiry(enquiry: Enquiry, endpoint = "/api/enquiry"): Promise<boolean> {
  const response = await fetch(endpoint, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(enquiry),
  });
  return response.ok;
}
