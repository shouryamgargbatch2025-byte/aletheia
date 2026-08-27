// In Vite dev with proxy or on Vercel in production, use relative '' path.
// In standalone local dev on port other than 5173, fallback to http://127.0.0.1:8000.
const isViteDev = typeof window !== 'undefined' && window.location.port === '5173';
const isVercelProd = typeof window !== 'undefined' && !window.location.hostname.includes('localhost') && !window.location.hostname.includes('127.0.0.1');

const API_BASE_URL = isViteDev || isVercelProd ? '' : 'http://127.0.0.1:8000';

export async function checkBackendHealth() {
  try {
    const res = await fetch(`${API_BASE_URL}/api/health`, { method: 'GET' });
    if (res.ok) {
      return await res.json();
    }
    return null;
  } catch {
    return null;
  }
}

export async function fetchFixtures() {
  try {
    const res = await fetch(`${API_BASE_URL}/api/fixtures`);
    if (res.ok) {
      return await res.json();
    }
  } catch (err) {
    console.warn('Failed to fetch fixtures from server, using local fallback:', err);
  }

  // Local fallback fixtures
  return {
    contradicted: {
      question: "Which Python function converts a string to uppercase, and does it mutate the original string?",
      answer: "In Python, the upper() method converts a string to uppercase. It modifies the string in place because Python strings are mutable objects.",
      context: "Python standard library documentation on string methods and data model."
    },
    supported: {
      question: "How does Python handle integer division, and what operator is used?",
      answer: "Python performs integer division using the // operator. It computes the floor of the division and returns an integer result.",
      context: "Python numeric types and operators reference."
    }
  };
}

export async function runVerification(answerInput) {
  const res = await fetch(`${API_BASE_URL}/api/verify`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(answerInput),
  });

  if (!res.ok) {
    let errorMsg = `Server error (${res.status})`;
    try {
      const errData = await res.json();
      if (errData.error) errorMsg = errData.error;
    } catch {}
    throw new Error(errorMsg);
  }

  return await res.json();
}
