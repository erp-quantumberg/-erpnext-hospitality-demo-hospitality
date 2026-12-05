import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import LandingApp from '../src/landing/LandingApp.vue'
import LoginApp from '../src/login/LoginApp.vue'

const LANDING_BOOT = {
  demo_enabled: true,
  contact_url: 'https://quantumberg.com/Contact',
  hero_file_name: 'hero-dashboard.webp',
  hero_file_exists: true,
  hero_width: 1600,
  hero_height: 1000,
  hero_asset_version: '1',
  bot_asset_version: '1',
  bot_still_asset_version: '1',
  bubble_asset_version: '1',
  tiles: Array.from({ length: 10 }, (_, i) => ({ name: 't' + i, title: 'Tile ' + i, description: 'd', staff_route: '/qdynamics-hospitality', guest_route: null, file_name: 'x.png', file_exists: true, width: 1600, height: 1000, asset_version: '1' })),
}

const LOGIN_BOOT = {
  demo_enabled: true,
  csrf_token: 'T',
  redirect_target: '/qdynamics-hospitality',
  demo_accounts: [
    { role_id: 'system-admin', label: 'System Admin' },
    { role_id: 'hotel-admin', label: 'Hotel Admin' },
    { role_id: 'front-desk', label: 'Front Desk' },
    { role_id: 'revenue', label: 'Revenue' },
    { role_id: 'finance', label: 'Finance' },
    { role_id: 'housekeeping', label: 'Housekeeping' },
  ],
}

function setBoot(obj) {
  document.body.innerHTML = '<script id="demo-boot" type="application/json">' + JSON.stringify(obj) + '</' + 'script>'
  window.history.replaceState({}, '', '/demo-login')
}

describe('LandingApp', () => {
  beforeEach(() => setBoot(LANDING_BOOT))
  it('renders single h1, header, hero, features, 10 gallery, cta, footer', () => {
    const wrapper = mount(LandingApp, { attachTo: document.body })
    expect(wrapper.findAll('h1').length).toBe(1)
    expect(wrapper.find('h1').attributes('id')).toBe('main-heading')
    expect(wrapper.find('.site-header').exists()).toBe(true)
    expect(wrapper.find('#home.hero').exists()).toBe(true)
    expect(wrapper.findAll('.feature-card').length).toBe(4)
    expect(wrapper.findAll('.gallery-card').length).toBe(10)
    expect(wrapper.find('.cta-band').exists()).toBe(true)
    expect(wrapper.find('.site-footer').exists()).toBe(true)
    expect(wrapper.find('.hero-bot-gif').exists()).toBe(true)
    expect(wrapper.find('.hero-bot-bubble').exists()).toBe(true)
    expect(wrapper.text()).not.toContain('Schedule Demo')
    expect(wrapper.find('.hero-or').text()).toBe('Or')
    const heroLink = wrapper.find('[data-hero-bot]')
    expect(heroLink.attributes('href')).toBe('https://quantumberg.com/Contact')
    expect(heroLink.attributes('target')).toBe('_blank')
    expect(heroLink.attributes('rel')).toBe('noopener noreferrer')
    expect(heroLink.find('[data-hero-bubble]').exists()).toBe(true)
    expect(wrapper.find('.hero-bot-gif').classes()).toContain('mix-blend-multiply')
    expect(wrapper.find('a[href="/demo-login"]').exists()).toBe(true)
  })
})

describe('LoginApp', () => {
  beforeEach(() => setBoot(LOGIN_BOOT))
  it('renders original structure + typed form + six roles', () => {
    const wrapper = mount(LoginApp, { attachTo: document.body })
    expect(wrapper.find('#demo-login-main.demo-login-page').exists()).toBe(true)
    expect(wrapper.find('.demo-login-column').exists()).toBe(true)
    expect(wrapper.find('.demo-login-brand').exists()).toBe(true)
    expect(wrapper.find('.demo-login-card').exists()).toBe(true)
    expect(wrapper.find('#demo-login-title').text()).toBe('Login to Quantumberg Hospitality')
    expect(wrapper.find('#demo-login-form').attributes('action')).toBe('/api/method/login')
    expect(wrapper.find('#demo-login-email').attributes('name')).toBe('usr')
    expect(wrapper.find('#demo-login-password').attributes('name')).toBe('pwd')
    expect(wrapper.find('#demo-typed-submit.demo-login-submit').exists()).toBe(true)
    expect(wrapper.find('#demo-password-toggle').attributes('aria-pressed')).toBe('false')
    expect(wrapper.find('a[href="/login#forgot"]').exists()).toBe(true)
    expect(wrapper.find('.demo-role-card').exists()).toBe(true)
    expect(wrapper.findAll('.demo-role-button').length).toBe(6)
    const roles = wrapper.findAll('[data-role-id]').map((n) => n.attributes('data-role-id'))
    expect(roles).toEqual(['system-admin', 'hotel-admin', 'front-desk', 'revenue', 'finance', 'housekeeping'])
    expect(wrapper.find('#demo-login-data').attributes('data-redirect')).toBe('/qdynamics-hospitality')
    expect(wrapper.find('[role="alert"]').attributes('aria-live')).toBe('polite')
  })
  it('password toggle flips type + aria-pressed', async () => {
    const wrapper = mount(LoginApp, { attachTo: document.body })
    const input = wrapper.find('#demo-login-password')
    expect(input.attributes('type')).toBe('password')
    await wrapper.find('#demo-password-toggle').trigger('click')
    expect(wrapper.find('#demo-login-password').attributes('type')).toBe('text')
    expect(wrapper.find('#demo-password-toggle').attributes('aria-pressed')).toBe('true')
  })
  it('hides roles when demo disabled', () => {
    setBoot({ ...LOGIN_BOOT, demo_enabled: false })
    const wrapper = mount(LoginApp, { attachTo: document.body })
    expect(wrapper.find('.demo-role-card').exists()).toBe(false)
  })
})
