import pytest

from app.services.ai.classifiers import ClassificationResult, MockClassifier


@pytest.mark.parametrize('title,description,category,priority', [
    ('Urgent invoice', 'Payment is blocked.', 'BILLING', 'HIGH'),
    ('Refund review', 'Not urgent. Please investigate a double charge.', 'BILLING', 'MEDIUM'),
    ('Invoice copy', 'No outage, just a copy for our records.', 'BILLING', 'LOW'),
    ('Password reset error', 'The invoice works but password reset fails.', 'ACCOUNT', 'MEDIUM'),
    ('Invoice export bug', 'The payment itself works; the download is broken.', 'TECHNICAL', 'MEDIUM'),
    ('Unblocked account', 'I can use the account normally.', 'ACCOUNT', 'MEDIUM'),
    ('Catalogin', 'General information pending.', 'OTHER', 'MEDIUM'),
    ('Server unavailable', 'Not urgent, but every employee cannot work.', 'TECHNICAL', 'HIGH'),
    ('Outage guide', 'How to recover from an outage? Documentation only.', 'TECHNICAL', 'LOW'),
    ('Display error', 'It is not urgent.', 'TECHNICAL', 'MEDIUM'),
    ('Hỏi mật khẩu', 'Xin tài liệu hướng dẫn, không khẩn cấp.', 'ACCOUNT', 'LOW'),
    ('Đăng nhập lỗi', 'Chỉ lỗi trên máy phụ; vẫn làm việc được trên máy chính.', 'ACCOUNT', 'MEDIUM'),
    ('Sự cố máy chủ', 'Toàn bộ đội bị chặn, không làm việc được.', 'TECHNICAL', 'HIGH'),
    ('Bản sao hóa đơn', 'Chưa cần xử lý gấp, xin bản sao khi thuận tiện.', 'BILLING', 'LOW'),
    ('Hoàn tiền', 'Không quá khẩn cấp nhưng cần kiểm tra khoản thu dư.', 'BILLING', 'MEDIUM'),
    ('Yêu cầu chung', 'Nhờ trả lời khi có thêm thông tin.', 'OTHER', 'MEDIUM'),
    ('Service outage', 'The service is down for all customers. Please send guidance while you restore service.', 'TECHNICAL', 'HIGH'),
    ('Service outage', 'The service is down for all customers. We can still read the help page.', 'TECHNICAL', 'HIGH'),
    ('Request review', 'This is not urgent. This is not a cosmetic issue: a refund failed.', 'BILLING', 'MEDIUM'),
    ('Misaligned layout', 'The cosmetic issue is minor, but the export is broken and needs repair.', 'TECHNICAL', 'MEDIUM'),
    ('No login issue', 'My login is fine. Please refund the duplicate subscription charge.', 'BILLING', 'MEDIUM'),
    ('Đăng nhập báo lỗi', 'Chỉ máy phụ gặp lỗi. Vẫn làm việc được trên máy chính.', 'ACCOUNT', 'MEDIUM'),
    ('Dang nhap bao loi', 'May phu gap loi. Van lam viec duoc tren may chinh.', 'ACCOUNT', 'MEDIUM'),
    ('Small display bug gap', 'A cosmetic gap between buttons; everything works.', 'TECHNICAL', 'LOW'),
    ('Hoàn tiền', 'Cần xử lý gấp.', 'BILLING', 'HIGH'),
    ('Hoan tien', 'Can xu ly gap.', 'BILLING', 'HIGH'),
    ('Outage guide', 'How to respond if the service is down?', 'TECHNICAL', 'LOW'),
])
def test_bilingual_general_rules(title, description, category, priority):
    classifier = MockClassifier()
    result = classifier.classify(title, description)
    assert result['category'] == category
    assert result['priority'] == priority
    assert result == classifier.classify(title, description)
    ClassificationResult.model_validate(result)


def test_accent_case_and_word_boundary_normalization():
    classifier = MockClassifier()
    assert classifier.classify('HOÀN TIỀN', 'Khẩn cấp')['category'] == 'BILLING'
    assert classifier.classify('hoan tien', 'khan cap')['priority'] == 'HIGH'
    assert classifier.classify('Payment', 'It is unblocked, not urgent')['priority'] == 'MEDIUM'


def test_extractive_summary_keeps_first_sentence_and_word_boundary():
    classifier = MockClassifier()
    short = classifier.classify('Support', 'First sentence. Unrelated second sentence.')['summary']
    assert short == 'Support: First sentence.'
    long = classifier.classify('Long request', 'word ' * 400)['summary']
    assert len(long) <= 300 and long.endswith('...') and not long.endswith('wor...')
    assert classifier.source == 'MOCK'


@pytest.mark.parametrize('description', [
    'The service is down and we need guidance.',
    'We are blocked and we need guidance.',
])
def test_asserted_impact_overrides_guidance(description):
    # This regression concerns priority, not routing the ambiguous word 'service'.
    assert MockClassifier().classify('Service incident', description)['priority'] == 'HIGH'
