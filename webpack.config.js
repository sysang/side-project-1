var path = require('path')

module.exports = {
    watch: true,
    mode: 'development',
    devtool: 'source-map',
    entry: {
        add_article: './articles/static_src/article/add_main.jsx'
    },
    output: {
        filename: 'add_article_bundle.js',
        path: path.resolve(__dirname, 'articles/static'),
    },
    module: {
        rules: [
            {
                test: /\.jsx$/,
                loader: 'babel-loader',
                exclude: /node_modules/,
            },
            {
                test: /\.css$/i,
                use: ['style-loader', 'css-loader?modules=true'],
            },
            {
              test: /\.(woff|woff2|eot|ttf|otf)$/i,
              type: 'asset/resource',
            },
        ]
    }
}
