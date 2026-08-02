import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const uploadReceipt = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await api.post('/receipts/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return response.data;
};

export const preprocessReceipt = async (receiptId) => {
  const response = await api.post(`/receipts/${receiptId}/preprocess`);
  return response.data;
};

export const extractReceipt = async (receiptId, enableRouting = false) => {
  const response = await api.post(`/receipts/${receiptId}/extract?enable_routing=${enableRouting}`);
  return response.data;
};

export const getReceiptResult = async (receiptId) => {
  const response = await api.get(`/receipts/${receiptId}/result`);
  return response.data;
};

export const getReceiptDetail = async (receiptId) => {
  const response = await api.get(`/receipts/${receiptId}`);
  return response.data;
};

export const listReceipts = async (params = {}) => {
  const response = await api.get('/receipts', { params });
  return response.data;
};

export const submitReview = async (receiptId, reviewData) => {
  const response = await api.put(`/receipts/${receiptId}/review`, reviewData);
  return response.data;
};

export const syncToZoho = async (receiptId, transactionType = 'expense') => {
  const response = await api.post(`/receipts/${receiptId}/zoho-sync`, { transaction_type: transactionType });
  return response.data;
};

export const getAnalytics = async () => {
  const response = await api.get('/analytics');
  return response.data;
};

export const getEvaluationResults = async () => {
  const response = await api.get('/evaluation/results');
  return response.data;
};

export default api;
