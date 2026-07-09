import { useState, useEffect } from 'react';
import { Bell, Check, CheckCheck } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';

interface Notification {
    id: string;
    tenantId: string;
    userId: string | null;
    type: string;
    title: string;
    body: string;
    read: boolean;
    createdAt: string;
    readAt: string | null;
}

const API_URL = 'http://127.0.0.1:8000/api/notifications';
const HEADERS = {
    'X-Tenant-Id': 't1',
    'X-User-Id': 'u1',
};

export default function NotificationBell() {
    const [notifications, setNotifications] = useState<Notification[]>([]);
    const [isOpen, setIsOpen] = useState(false);
    const [unreadCount, setUnreadCount] = useState(0);


    const fetchNotifications = async () => {
        try {
            const response = await fetch(API_URL, { headers: HEADERS });
            if (!response.ok) throw new Error('Network response was not ok');
            const data = await response.json();
            setNotifications(data);
            setUnreadCount(data.filter((n: Notification) => !n.read).length);
        } catch (error) {
            console.error('Failed to fetch notifications:', error);
        }
    };


    useEffect(() => {
        fetchNotifications();
        const interval = setInterval(fetchNotifications, 15000);
        return () => clearInterval(interval);
    }, []);


    const markAsRead = async (id: string) => {
        try {
            await fetch(`${API_URL}/${id}/read`, {
                method: 'PATCH',
                headers: HEADERS,
            });

            setNotifications((prev) =>
                prev.map((n) => (n.id === id ? { ...n, read: true } : n))
            );
            setUnreadCount((prev) => Math.max(0, prev - 1));
        } catch (error) {
            console.error('Failed to mark as read', error);
        }
    };


    const markAllAsRead = async () => {
        try {
            await fetch(`${API_URL}/read-all`, {
                method: 'PATCH',
                headers: HEADERS,
            });
            setNotifications((prev) => prev.map((n) => ({ ...n, read: true })));
            setUnreadCount(0);
        } catch (error) {
            console.error('Failed to mark all as read', error);
        }
    };

    return (
        <div style={{ position: 'relative', fontFamily: 'system-ui, sans-serif' }}>

            <button
                onClick={() => setIsOpen(!isOpen)}
                style={{ background: 'none', border: 'none', cursor: 'pointer', position: 'relative', padding: '8px' }}
            >
                <Bell size={24} color="#374151" />
                {unreadCount > 0 && (
                    <span style={{
                        position: 'absolute', top: 0, right: 0, background: '#ef4444',
                        color: 'white', borderRadius: '50%', padding: '2px 6px',
                        fontSize: '12px', fontWeight: 'bold', border: '2px solid white'
                    }}>
                        {unreadCount}
                    </span>
                )}
            </button>


            {isOpen && (
                <div style={{
                    position: 'absolute', top: '50px', right: 0, width: '380px',
                    background: 'white', border: '1px solid #e5e7eb', borderRadius: '12px',
                    boxShadow: '0 10px 15px -3px rgba(0,0,0,0.1)', zIndex: 50
                }}>

                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '16px', borderBottom: '1px solid #e5e7eb' }}>
                        <h3 style={{ margin: 0, fontSize: '16px', fontWeight: '600', color: '#111827' }}>Notifications</h3>
                        {unreadCount > 0 && (
                            <button onClick={markAllAsRead} style={{
                                background: 'none', border: 'none', color: '#3b82f6',
                                cursor: 'pointer', fontSize: '14px', display: 'flex', alignItems: 'center', gap: '4px'
                            }}>
                                <CheckCheck size={16} /> Mark all read
                            </button>
                        )}
                    </div>

                    <div style={{ maxHeight: '400px', overflowY: 'auto' }}>
                        {notifications.length === 0 ? (
                            <p style={{ padding: '24px', textAlign: 'center', color: '#6b7280', margin: 0 }}>You're all caught up!</p>
                        ) : (
                            notifications.map((notif) => (
                                <div key={notif.id} style={{
                                    padding: '16px', borderBottom: '1px solid #f3f4f6',
                                    background: notif.read ? 'white' : '#eff6ff',
                                    transition: 'background-color 0.2s'
                                }}>
                                    <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '6px' }}>
                                        <strong style={{ fontSize: '14px', color: '#111827' }}>{notif.title}</strong>
                                        <span style={{ fontSize: '12px', color: '#6b7280' }}>
                                            {formatDistanceToNow(new Date(notif.createdAt))} ago
                                        </span>
                                    </div>
                                    <p style={{ margin: '0 0 12px 0', fontSize: '14px', color: '#4b5563', lineHeight: '1.4' }}>
                                        {notif.body}
                                    </p>

                                    {!notif.read && (
                                        <button onClick={() => markAsRead(notif.id)} style={{
                                            background: 'none', border: 'none', color: '#2563eb', cursor: 'pointer',
                                            fontSize: '13px', padding: 0, display: 'flex', alignItems: 'center', gap: '4px', fontWeight: '500'
                                        }}>
                                            <Check size={14} /> Mark as read
                                        </button>
                                    )}
                                </div>
                            ))
                        )}
                    </div>
                </div>
            )}
        </div>
    );
}