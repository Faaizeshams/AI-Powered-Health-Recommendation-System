import axios from "axios";

const API_BASE_URL = "http://127.0.0.1:8000";

export const predictDisease = async (diseaseType: 'heart' | 'diabetes', data: any) => {
  try {
    const response = await axios.post(`${API_BASE_URL}/predict/${diseaseType}`, data);
    return response.data;
  } catch (error) {
    console.error(`Error predicting ${diseaseType} disease:`, error);
    throw error;
  }
};

export const extractHeartReport = async (file: File) => {
  try {
    const formData = new FormData();
    formData.append("file", file);
    const response = await axios.post(`${API_BASE_URL}/extract/heart`, formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return response.data;
  } catch (error) {
    console.error(`Error extracting heart report:`, error);
    throw error;
  }
};
