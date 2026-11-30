import './App.css';
import { BrowserRouter as Router, Route, Routes } from 'react-router-dom';
import Layout from './components/Layout';
import Home from './components/Home';
import Gallery from './components/gallery/Gallery';
import SubmissionUpload from './components/submission/SubmissionUpload';
import SubmissionPage from './components/submission/SubmissionPage';
import LoginPage from './components/user/LoginPage';
import SignUpPage from './components/user/SignUpPage';
import AuthProvider from './contexts/AuthProvider';
import AdminDashboard from './components/admin/AdminDashboard';
import PendingSubs from './components/admin/PendingSubs';
import TagManagement from './components/admin/TagManagement';
import DeletionSubs from './components/admin/DeletionSubs';
import EquipManagement from './components/admin/EquipManagement';
import UserProfile from './components/user/UserProfile';
import AccountSettings from './components/user/AccountSettings';
import PrivacyPolicy from './components/static/PrivacyPolicy';
import TermsConditions from './components/static/TermsConditions';
import About from './components/static/About';
import Rules from './components/static/Rules';
import NewsPage from './components/news/NewsPage';
import ArticlePage from './components/news/ArticlePage';
import { Analytics } from '@vercel/analytics/react';
import SubmissionEdit from './components/submission/SubmissionEdit';
import NewDashboard from './components/user/NewDashboard';
import UsersList from './components/UsersList';
import PasswordRecovery from './components/user/PasswordRecovery';
import { ToastProvider } from './contexts/ToastProvider';
import ArticleCreate from './components/news/ArticleCreate';

function App() {
  return (
    <AuthProvider>
      <ToastProvider>
        <Router basename='/'>
          <Routes>
            <Route element={<Layout />}>
              <Route path='/' element={<Home />} />
              <Route path='/gallery' element={<Gallery />} />
              <Route path='/upload' element={<SubmissionUpload />} />
              <Route path='/fashion/id/:id' element={<SubmissionPage />} />
              <Route path='/fashion/edit/:id' element={<SubmissionEdit />} />
              <Route path='/profile/:username' element={<UserProfile />} />
              <Route path='/account/dashboard' element={<NewDashboard />} />
              <Route path='/account/settings' element={<AccountSettings />} />
              <Route path='/privacy' element={<PrivacyPolicy />} />
              <Route path='/terms' element={<TermsConditions />} />
              <Route path='/about' element={<About />} />
              <Route path='/guidelines' element={<Rules />} />
              <Route path='/news' element={<NewsPage />} />
              <Route path='/news/create' element={<ArticleCreate />} />
              <Route path='/news/article/:id' element={<ArticlePage />} />
              <Route path='/users' element={<UsersList />} />
            </Route>
            <Route path='/login' element={<LoginPage />} />
            <Route path='/register' element={<SignUpPage />} />
            <Route path='/recover' element={<PasswordRecovery />} />
            <Route path='/admin' element={<AdminDashboard />}>
              <Route path='/admin/pending' element={<PendingSubs />} />
              <Route path='/admin/tags' element={<TagManagement />} />
              <Route path='/admin/equip' element={<EquipManagement />} />
              <Route path='/admin/deletion' element={<DeletionSubs />} />
            </Route>
          </Routes>
        </Router>
      </ToastProvider>
      <Analytics />
    </AuthProvider>
  )
}

export default App
