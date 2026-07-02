import * as yup from 'yup'

export const loginSchema = yup.object({
  username: yup.string().required('请输入用户名'),
  password: yup.string().required('请输入密码').min(8, '密码至少8位'),
  remember_me: yup.boolean(),
})

export const passwordSchema = yup.object({
  old_password: yup.string().required('请输入原密码'),
  new_password: yup.string().required('请输入新密码').min(8, '密码至少8位'),
})
